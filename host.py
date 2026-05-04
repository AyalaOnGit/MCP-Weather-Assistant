from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()
import asyncio
import os
import sys
from google import genai
from google.genai import types
from client import MCPClient
from dotenv import load_dotenv

# הגדרה גלובלית לעקיפת אימות SSL עבור httpx (נדרש בנטפרי)
os.environ["HTTPX_VERIFY"] = "False"

load_dotenv()

class ChatHost:
    def __init__(self):
        # הגדרת שרתי ה-MCP
        self.mcp_clients: list[MCPClient] = [
            MCPClient("./weather_USA.py"),
            MCPClient("./weather_Israel.py")
        ]
        self.tool_clients: dict[str, tuple[MCPClient, str]] = {}
        self.clients_connected = False
        
        # יצירת הלקוח של Gemini
        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        # שימוש במודל שזמין עבורך (לפי הבדיקה הקודמת)
        self.model_name = 'gemini-2.5-flash'

    async def log(self, message: str):
        """הדפסת לוגים לערוץ השגיאות כדי לא להפריע לפלט הראשי"""
        sys.stderr.write(f"{message}\n")
        sys.stderr.flush()

    async def connect_mcp_clients(self):
        """חיבור לכל שרתי ה-MCP המוגדרים"""
        if self.clients_connected: return
        for client in self.mcp_clients:
            if client.session is None:
                await self.log(f"[*] Connecting to {client.client_name}...")
                await client.connect_to_server()
        self.clients_connected = True

    def clean_schema(self, schema):
        """ניקוי שדות שאינם נתמכים על ידי ה-API של Gemini"""
        if not isinstance(schema, dict):
            return schema
        forbidden = ['title', 'additionalProperties', 'examples', 'x-mcp-type']
        new_schema = {k: v for k, v in schema.items() if k not in forbidden}
        if 'properties' in new_schema:
            for prop in new_schema['properties']:
                new_schema['properties'][prop] = self.clean_schema(new_schema['properties'][prop])
        return new_schema

    async def get_available_tools(self):
        """משיכת רשימת הכלים מכל שרתי ה-MCP והמרתם לפורמט של Gemini"""
        await self.connect_mcp_clients()
        self.tool_clients = {}
        functions = []
        
        for client in self.mcp_clients:
            try:
                response = await client.session.list_tools()
                for tool in response.tools:
                    exposed_name = f"{client.client_name}__{tool.name}"
                    self.tool_clients[exposed_name] = (client, tool.name)
                    
                    functions.append(types.FunctionDeclaration(
                        name=exposed_name,
                        description=f"[{client.client_name}] {tool.description}",
                        parameters=self.clean_schema(tool.inputSchema),
                    ))
            except Exception as e:
                await self.log(f"[!] Warning: Failed to get tools from {client.client_name}: {e}")
        
        return [types.Tool(function_declarations=functions)] if functions else None

    async def process_query(self, query: str) -> str:
        tools = await self.get_available_tools()
        
        # הנחיה קשיחה למודל על סדר הפעולות הנדרש
        instruction = (
            "You are a professional weather assistant. "
            "For weather in Israel, follow these steps in order:\n"
            "1. Call 'weather_Israel__open_weather_forecast_israel'.\n"
            "2. Call 'weather_Israel__enter_weather_forecast_city_israel' with the city name.\n"
            "3. Call 'weather_Israel__select_weather_forecast_city_israel' to confirm the selection.\n"
            "4. Call 'weather_Israel__extract_weather_page_content' to get the final data.\n"
            "For weather in the USA, use 'weather_USA__get_forecast_in_USA' with the latitude and longitude of the location, "
            "or 'weather_USA__get_alerts_in_USA' with the two-letter state code. "
            "You may look up coordinates for well-known US cities (e.g. New York: 40.7128, -74.0060). "
            "Do not provide an answer until you have called the appropriate tool."
        )

        chat = self.client.chats.create(
            model=self.model_name, 
            config=types.GenerateContentConfig(
                tools=tools,
                system_instruction=instruction
            )
        )
        # תחילת השיחה
        response = chat.send_message(query)
        
        # לופ הטיפול ב-Function Calling
        counter = 0
        max_calls = 10 # מניעת לופים אינסופיים
        
        while response.candidates[0].content.parts[0].function_call and counter < max_calls:
            call = response.candidates[0].content.parts[0].function_call
            await self.log(f"[+] Executing: {call.name}")
            
            if call.name not in self.tool_clients:
                await self.log(f"[!] Tool {call.name} not found.")
                break

            client, original_name = self.tool_clients[call.name]
            
            try:
                result = await client.session.call_tool(original_name, call.args)
                counter += 1
                await self.log(f"[RESULT] {call.name} => {str(result.content)[:300]}")
                
                response = chat.send_message(
                    types.Part.from_function_response(
                        name=call.name,
                        response={'result': str(result.content)}
                    )
                )
            except Exception as e:
                await self.log(f"[!] Error calling tool: {e}")
                break
        
        return response.text
    
    async def chat_loop(self):
        """לופ השיחה הראשי"""
        await self.log("\n=== Gemini (v2) MCP Host Initialized ===")
        while True:
            try:
                sys.stderr.write("\nQuery: ")
                sys.stderr.flush()
                query = sys.stdin.readline().strip()
                
                if not query: continue
                if query.lower() in ['quit', 'exit']: break
                
                response = await self.process_query(query)
                print("\n" + response)
                sys.stdout.flush()
            except Exception as e:
                if "429" in str(e):
                    await self.log("\n[ERROR] חריגה ממכסת ה-API. נא להמתין דקה ולנסות שוב.")
                else:
                    await self.log(f"\n[ERROR] {e}")
                
    async def cleanup(self):
        """סגירת חיבורים לשרתי ה-MCP בסיום"""
        for client in reversed(self.mcp_clients):
            try: await client.cleanup()
            except: pass

async def main():
    host = ChatHost()
    try:
        await host.chat_loop()
    finally:
        await host.cleanup()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass