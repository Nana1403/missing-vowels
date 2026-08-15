from game import check_answer, hide_vowels, normalize_answer, reveal_vowel, score_answer


def test_hide_vowels_preserves_consonants_and_spaces():
    assert hide_vowels("Computer Science") == "C_mp_t_r Sc__nc_"


def test_hard_mode_can_hide_y():
    assert hide_vowels("cryptography", include_y=True) == "cr_pt_gr_ph_"


def test_answer_comparison_is_case_and_whitespace_insensitive():
    assert normalize_answer("  Blue   Whale ") == "blue whale"
    assert check_answer(" ELEPHANT ", "elephant")


def test_reveal_only_one_vowel():
    assert reveal_vowel("b_n_n_", "banana") == "ban_n_"


def test_scoring_combines_documented_bonuses():
    points, bonuses = score_answer("hard", streak=5, elapsed=3, used_hint=False)
    assert points == 55
    assert len(bonuses) == 4
