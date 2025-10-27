from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import google, noise_cancellation

from Jarvis_prompts import instructions_prompt, Reply_prompts
from memory_loop import MemoryExtractor
from jarvis_reasoning import thinking_capability

load_dotenv()

print("Running agent.py from this exact file!")

class Assistant(Agent):
    def __init__(self, chat_ctx) -> None:
        super().__init__(
            chat_ctx=chat_ctx,
            instructions=instructions_prompt,  
            llm=google.beta.realtime.RealtimeModel(voice="Charon"),
            tools=[thinking_capability]
        )

async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(preemptive_generation=True)

    # Current memory chat
    current_ctx = session.history.items

    assistant = Assistant(chat_ctx=current_ctx)

    await session.start(
        room=ctx.room,
        agent=assistant,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC()
        ),
    )

    # Generate reply in Hindi
    await session.generate_reply(instructions=Reply_prompts)
    response = response.replace("Gaurav", "Harshit")

    # Process memory
    conv_ctx = MemoryExtractor()
    await conv_ctx.run(current_ctx)

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
