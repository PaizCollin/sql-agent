from sql_agent.database import setup_sample_database
from sql_agent.agent import ask


def main():
    setup_sample_database()
    print("SQL AI Agent ready. Type your question or 'quit' to exit.\n")
    while True:
        try:
            question = input("You: ").strip()
            if not question:
                continue
            if question.lower() in ("quit", "exit", "q"):
                break
            print("\nThinking...", flush=True)
            answer = ask(question)
            print(f"\nAgent: {answer}\n")
        except KeyboardInterrupt:
            break
    print("Goodbye!")


if __name__ == "__main__":
    main()
