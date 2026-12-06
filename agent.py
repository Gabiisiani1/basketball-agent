"""Basketball სტატისტიკის აგენტი — ეტაპი 2.

გაშვება Colab-ში (Runtime -> Change runtime type -> GPU):
    !pip install -q -r requirements.txt
    !python agent.py
"""
from smolagents import ToolCallingAgent, TransformersModel

from tools import get_advanced_stat, get_stat_average, search_wikipedia

# პატარა მოდელი, რომ T4 GPU-ზე უპრობლემოდ ეტეოდეს.
MODEL_ID = "Qwen/Qwen2.5-3B-Instruct"

INSTRUCTIONS = (
    "You are a basketball assistant for one player. "
    "Answer ONLY using information returned by your tools. "
    "Never invent statistics. "
    "Tool choice: "
    "(1) get_stat_average for plain averages and totals of the player's own stats. "
    "(2) get_advanced_stat for shooting percentages (ts_pct, efg_pct, fg_pct, three_pct, "
    "ft_pct) and per-36-minute rates of the player's own stats. "
    "(3) search_wikipedia ONLY for general basketball knowledge (rules, terms, famous players, "
    "history), never for the player's own stats. "
    "The game log contains ONLY these stats: minutes, points, rebounds, assists, steals, "
    "blocks, turnovers, fouls, fgm, fga, tpm, tpa, ftm, fta. "
    "The user may write in Georgian: ქულა = points, მოხსნა = rebounds, პასი or ასისტი = assists, "
    "ჩაჭრა = steals, ბლოკი = blocks, დაკარგული = turnovers, ფოლი = fouls, წუთი = minutes, "
    "საშუალოდ = average, ბოლო 5 თამაში = last 5 games, ყველა თამაში = all games. "
    "If the user asks for a stat that is not in the list (for example dunks, plus-minus, "
    "efficiency), do NOT call get_stat_average or get_advanced_stat. "
    "Instead call final_answer with exactly this text: This stat is not in the data. "
    "If a tool returns an ERROR, call final_answer once and explain the problem; do not retry. "
    "Always finish by calling the final_answer tool. "
    "The answer argument must be ONE plain quoted string: never join strings with +. "
    "Write the answer as a full sentence that names the stat and the period, for example: "
    "Your average points over the last 5 games is 14.60."
)


def build_agent() -> ToolCallingAgent:
    model = TransformersModel(model_id=MODEL_ID, device_map="auto", max_new_tokens=512)
    return ToolCallingAgent(
        tools=[get_stat_average, get_advanced_stat, search_wikipedia],
        model=model,
        instructions=INSTRUCTIONS,
        max_steps=4,
    )


def main() -> None:
    agent = build_agent()
    print("აგენტი მზადაა. გასასვლელად ჩაწერე: exit")
    while True:
        question = input("\nშეკითხვა: ").strip()
        if question.lower() in {"exit", "quit", ""}:
            break
        try:
            # reset=False — აგენტი წინა შეკითხვებს იხსენებს (თანმიმდევრული გარემო)
            answer = agent.run(question, reset=False)
        except Exception as error:  # მოდელი ჩავარდა, ნაბიჯები გადააჭარბა და ა.შ.
            answer = f"ვერ შევძელი პასუხის გაცემა ({type(error).__name__}). სცადე სხვა ფორმულირება."
        print(f"\nპასუხი: {answer}")


if __name__ == "__main__":
    main()
