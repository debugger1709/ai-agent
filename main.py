import os
import argparse
import sys

from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function

def main():
    print("Hello from ai-agent!")
    parser = argparse.ArgumentParser(description="chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("No Gemini API key found")
    client = genai.Client(api_key=api_key)

    for _ in range(20):
        result = generate_content(args, messages, client)
        
        if result is None:
            return
            
        response, function_responses = result
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
            if function_responses:
                messages.append(types.Content(role="user", parts=function_responses))

    print("Too many loops")
    sys.exit(1)


def generate_content(args, messages, client):
    response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt,
                temperature=0),
            )
    if response.usage_metadata == None:
        raise RuntimeError("No meta data found")
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    if not response.function_calls:
        print("Response:")
        print(response.text)
        return
    
    function_reponses = []
    for function_call in response.function_calls:
        print(f"Calling function: {function_call.name}({function_call.args}) from main")
        function_call_result = call_function(function_call, args.verbose)
        if not function_call_result.parts:
            raise Exception("Error: empty or no parts")
        if not function_call_result.parts[0].function_response:
            raise Exception("Error: empty or no function response")
        if args.verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
        function_reponses.append(function_call_result.parts[0])
    
    return response, function_reponses
    #print(response.text)

if __name__ == "__main__":
    main()
