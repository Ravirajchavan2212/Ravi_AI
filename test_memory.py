
from memory import (
    load_memory,
    search_memory,
    add_memory,
    delete_memory
)


def test_memory():

    print("========== RAVI AI STRUCTURED MEMORY TEST ==========")

    # TEST 1: LOAD MEMORY
    print("\nTEST 1: LOAD STRUCTURED MEMORY")

    memories = load_memory()

    assert isinstance(memories, list)

    for item in memories:
        assert isinstance(item, dict)
        assert "category" in item
        assert "content" in item
        assert "created_at" in item

    print("PASS: Structured memories loaded.")
    print("Total memories:", len(memories))

    # TEST 2: EDUCATION SEARCH
    print("\nTEST 2: SEARCH EDUCATION")

    results = search_memory("What am I studying?")

    print("Results:", results)

    assert any("E&TC" in item for item in results)

    print("PASS: Education memory found.")

    # TEST 3: PROGRAMMING SEARCH
    print("\nTEST 3: SEARCH PROGRAMMING")

    results = search_memory(
        "Which programming language am I learning?"
    )

    print("Results:", results)

    assert any("python" in item.lower() for item in results)

    print("PASS: Programming memory found.")

    # TEST 4: ADD MEMORY
    print("\nTEST 4: ADD MEMORY")

    message = add_memory("I am interested in VLSI engineering.")

    print(message)

    memories = load_memory()

    assert any(
        item["content"] == "I am interested in VLSI engineering."
        for item in memories
    )

    print("PASS: New structured memory saved.")

    # TEST 5: DUPLICATE PREVENTION
    print("\nTEST 5: DUPLICATE PREVENTION")

    message = add_memory("I am interested in VLSI engineering.")

    print(message)

    assert message == "I already remember this information."

    print("PASS: Duplicate prevention works.")

    print("\n========== ALL TESTS PASSED ==========")


if __name__ == "__main__":
    test_memory()
