import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

from openai import OpenAI
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser

from langchain.memory import ConversationBufferMemory
from pydantic import BaseModel, Field

from persistence import save_interaction
from terraform import run_terraform
from validators import validate

# Pydantic schema for structured outputs
class TerraformAction(BaseModel):
    module: str = Field(description="Terraform module to use, e.g., 'ec2' or 's3'")
    variables: dict = Field(description="Key-value pairs of Terraform variables")

# Setup LLM + parser
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
parser = PydanticOutputParser(pydantic_object=TerraformAction)

# Prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an AI agent that converts natural language requests into Terraform actions. "
               "Always respond in JSON format with keys: module and variables. "
               "Modules supported: ec2, s3."),
    ("user", "{input}")
])


# Memory for ongoing conversation
memory = ConversationBufferMemory(return_messages=True)

def chat_with_agent(user_input: str):
    try:
        # Save user input to memory
        memory.chat_memory.add_user_message(user_input)

        # LangChain chain: prompt → LLM → parser
        chain = prompt | llm | parser
        action: TerraformAction = chain.invoke({"input": user_input})

        module = action.module
        vars = action.variables

        # Validate required inputs
        missing = validate(module, vars)
        while missing:
            # Ask user for missing inputs
            print(f"❓ Missing inputs for {module}: {', '.join(missing)}")
            for m in missing:
                value = input(f"👉 Please provide value for {m}: ")
                vars[m] = value

            # Revalidate
            missing = validate(module, vars)

        # Run Terraform
        module_dir = f"terraform/modules/{module}"
        plan_output = run_terraform(module_dir, vars, action="apply")

        # Save in persistence + memory
        save_interaction(user_input, module, plan_output[:500])
        memory.chat_memory.add_ai_message(f"{module.upper()} created successfully.")

        return f"✅ {module.upper()} created successfully.\n\n{plan_output[:300]}..."

    except Exception as e:
        save_interaction(user_input, "error", str(e))
        memory.chat_memory.add_ai_message(f"Error: {str(e)}")
        return f"❌ Error: {str(e)}"


if __name__ == "__main__":
    while True:
        user_in = input(">>> ")
        if user_in.lower() in ["exit", "quit"]:
            break
        print(chat_with_agent(user_in))
