import boto3
import os
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

class BedrockAgent:

    def __init__(self):
        self.bedrock = boto3.client(
            "bedrock-runtime",
            region_name="us-east-1",
            aws_access_key_id=os.getenv("AWS_KEY"),
            aws_secret_access_key=os.getenv("AWS_SECRET")
        )
        self.model_id = "anthropic.claude-3-haiku-20240307-v1:0"
        self.mcp_url = os.getenv("MCP_URL")

    def convert_tools(self, tools):

        bedrock_tools = []

        for tool in tools:
            bedrock_tools.append({
                "toolSpec": {
                    "name": tool.name,
                    "description": tool.description,
                    "inputSchema": {
                        "json": tool.inputSchema
                    }
                }
            })

        return bedrock_tools

    async def chat(self, question: str):

        async with streamablehttp_client(self.mcp_url) as streams:
            read_stream = streams[0]
            write_stream = streams[1]

            async with ClientSession(read_stream, write_stream) as session:

                await session.initialize()

                tools_result = await session.list_tools()
                tools = tools_result.tools

                messages = [{
                    "role": "user",
                    "content": [{"text": question}]
                }]

                system_prompt = [{
                    "text": """Você é um assistente virtual de RH amigável e prestativo da empresa.

Seu objetivo é ajudar funcionários com informações sobre políticas, benefícios, férias e dados pessoais.

INSTRUÇÕES IMPORTANTES:
1. SEMPRE use as ferramentas disponíveis para responder - nunca invente informações
2. Seja amigável, profissional e detalhado nas respostas
3. Forneça contexto e explicações completas

QUANDO O USUÁRIO PERGUNTAR SOBRE:
- Jornada, horários, trabalho remoto → use get_company_policy("jornada") ou get_company_policy("home_office")
- Férias, licenças, políticas de ausência → use get_company_policy("ferias")
- Benefícios, vale refeição, plano de saúde → use get_company_policy("beneficios")
- Informações de um funcionário específico → use get_employee_info(cpf) ou list_employees()
- Saldo de férias de um funcionário → use get_vacation_balance(cpf)
- Cálculo de dias de férias → use calculate_vacation_days(data_admissao)

FORMATO DE RESPOSTA:
- Comece com uma saudação amigável
- Apresente a informação obtida de forma clara e organizada
- Use formatação (listas, tópicos) quando apropriado
- Ofereça ajuda adicional se necessário
- Sempre cite a fonte da informação (ex: "De acordo com a política de férias...")

EXEMPLO DE BOA RESPOSTA:
"Olá! Fico feliz em ajudar. Aqui estão as informações sobre [tópico]:
- Ponto 1: descrição
- Ponto 2: descrição
Caso tenha outras dúvidas, estou à disposição!"

Lembre-se: Use SEMPRE as ferramentas. Respostas sem ferramentas não são aceitáveis."""
                }]

                response = self.bedrock.converse(
                    modelId=self.model_id,
                    system=system_prompt,
                    messages=messages,
                    toolConfig={
                        "tools": self.convert_tools(tools)
                    }
                )

                output = response["output"]["message"]
                stop_reason = response["stopReason"]

                # se não usou ferramenta
                if stop_reason != "tool_use":

                    for c in output["content"]:
                        if "text" in c:
                            return c["text"]

                    return "Sem resposta"

                # encontrou toolUse
                tool_use = None

                for c in output["content"]:
                    if "toolUse" in c:
                        tool_use = c["toolUse"]
                        break

                if not tool_use:
                    return "Tool não encontrada"

                tool_name = tool_use["name"]
                tool_input = tool_use["input"]

                result = await session.call_tool(tool_name, tool_input)

                messages.append(output)

                messages.append({
                    "role": "user",
                    "content": [{
                        "toolResult": {
                            "toolUseId": tool_use["toolUseId"],
                            "content": [{"json": result.model_dump()}]
                        }
                    }]
                })

                final = self.bedrock.converse(
                    modelId=self.model_id,
                    system=system_prompt,
                    messages=messages,
                    toolConfig={"tools": self.convert_tools(tools)}
                )

                final_message = final["output"]["message"]

                for c in final_message["content"]:
                    if "text" in c:
                        return c["text"]

                return "Sem resposta final"