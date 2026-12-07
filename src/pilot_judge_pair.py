"""Run four live single-pair judgments against the Q6 rubric."""

from src.judge_relevance import REPO_ROOT, judge_pair, load_query_rules

QUERY_ID = "Q6"
CASES = [
    {
        "name": "Scratch pancakes without eggs",
        "expected": "1",
        "expected_reason": "The batter contains buttermilk and no egg ingredients or mix.",
        "recipe": {
            "title": "Scratch Buttermilk Pancakes",
            "ingredients": [
                "1 cup all-purpose flour",
                "1 cup buttermilk",
                "1 teaspoon baking powder",
                "1 tablespoon vegetable oil",
            ],
            "directions": [
                "Whisk the flour and baking powder. Stir in the buttermilk and oil.",
                "Pour rounds of batter onto a hot griddle. Flip when bubbles form and cook through.",
            ],
        },
    },
    {
        "name": "Wrong dish",
        "expected": "0",
        "expected_reason": "The recipe makes biscuits.",
        "recipe": {
            "title": "Buttermilk Biscuits",
            "ingredients": [
                "2 cups all-purpose flour",
                "1 tablespoon baking powder",
                "6 tablespoons butter",
                "3/4 cup buttermilk",
            ],
            "directions": [
                "Cut the butter into the flour and baking powder. Stir in the buttermilk.",
                "Pat out the dough, cut it into rounds, and bake the biscuits until golden.",
            ],
        },
    },
    {
        "name": "Egg added to pancake batter",
        "expected": "0",
        "expected_reason": "The directions explicitly mix an egg into the batter.",
        "recipe": {
            "title": "Buttermilk Pancakes",
            "ingredients": [
                "1 cup all-purpose flour",
                "1 cup buttermilk",
                "1 teaspoon baking powder",
                "1 large egg",
            ],
            "directions": [
                "Beat the egg with the buttermilk. Stir into the flour and baking powder.",
                "Cook spoonfuls of the batter on a hot griddle, turning once.",
            ],
        },
    },
    {
        "name": "Pancake mix with unspecified egg content",
        "expected": "needs_review",
        "expected_reason": "The recipe gives no ingredient list for the buttermilk pancake mix.",
        "recipe": {
            "title": "Quick Buttermilk Pancakes",
            "ingredients": [
                "1 cup complete buttermilk pancake mix",
                "3/4 cup water",
            ],
            "directions": [
                "Stir the buttermilk pancake mix and water into a batter.",
                "Pour onto a hot griddle and cook until both sides are golden.",
            ],
        },
    },
]


def main():
    query = load_query_rules(REPO_ROOT / "evaluation" / "query_set_upload.csv")[QUERY_ID]
    print(f"Query {QUERY_ID} - {query['query']}")
    matches = 0

    for index, case in enumerate(CASES, start=1):
        print(f"\n{index}. {case['name']}", flush=True)
        # Send only the rubric and recipe. Compare the expected result locally.
        judgment = judge_pair(query, case["recipe"])
        expected = case["expected"]
        actual = judgment["decision"]
        matches += actual == expected
        print(f"Expected {expected} | Returned {actual}")
        print(f"Expected evidence - {case['expected_reason']}")
        print(f"Judge's reason - {judgment['reason']}")

    print(f"\nDecisions matched in {matches}/{len(CASES)} cases. Review the reasons above.")
    return 0 if matches == len(CASES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
