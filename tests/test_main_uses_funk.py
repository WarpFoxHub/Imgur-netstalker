"""Тесты для all_methods/main_uses_funk.py."""
import string

from all_methods.main_uses_funk import random_string_img, random_string_video

ALLOWED_CHARS = set(string.ascii_letters + string.digits)
URL_PREFIX_IMG = 'https://i.imgur.com/'
URL_SUFFIX_IMG = '_d.webp?maxwidth=520&shape=thumb&fidelity=high'

URL_PREFIX_VIDEO = 'https://i.imgur.com/'
URL_SUFFIX_VIDEO = '_lq.mp4'


def test_returns_tuple_of_two_strings_img():
    result = random_string_img()

    assert isinstance(result, tuple)
    assert len(result) == 2
    url, img_id = result
    assert isinstance(url, str)
    assert isinstance(img_id, str)


def test_id_has_7_allowed_chars_img():
    _, img_id = random_string_img()

    assert len(img_id) == 7
    assert set(img_id) <= ALLOWED_CHARS


def test_url_is_built_from_id_img():
    url, img_id = random_string_img()

    assert url == URL_PREFIX_IMG + img_id + URL_SUFFIX_IMG


def test_results_are_random_img():
    ids = {random_string_img()[1] for _ in range(20)}

    assert len(ids) > 1


def test_fixed_seed_gives_same_result_img():
    import random

    random.seed(42)
    first = random_string_img()
    random.seed(42)
    second = random_string_img()

    assert first == second


def test_return_tuple_of_two_strings_video():
    result = random_string_video()

    assert isinstance(result, tuple)
    assert len(result) == 2
    url, video_id = result
    assert isinstance(url, str)
    assert isinstance(video_id, str)


def test_id_has_7_allowed_chars_video():
    _, video_id = random_string_video()

    assert len(video_id) == 7
    assert set(video_id) <= ALLOWED_CHARS


def test_url_is_build_from_id_video():
    url, video_id = random_string_video()

    assert url == URL_PREFIX_VIDEO + video_id + URL_SUFFIX_VIDEO


def test_result_are_random_video():
    ids = {random_string_video()[1] for _ in range(20)}

    assert len(ids) > 1


def test_fixed_seed_gives_same_result_video():
    import random

    random.seed(42)
    first = random_string_video()
    random.seed(42)
    second = random_string_video()

    assert first == second
