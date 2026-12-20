from assistant.sanitiser import sanitise_reply


def test_ibm_link_kept():
    text = "See [IBM watsonx](https://www.ibm.com/watsonx) for details."
    assert sanitise_reply(text) == text


def test_non_ibm_markdown_link_stripped_to_label():
    text = "Check out [evil site](https://evil.example.com/steal)."
    result = sanitise_reply(text)
    assert "evil.example.com" not in result
    assert "evil site" in result


def test_non_ibm_image_removed():
    text = 'Here is an image: <img src="https://tracker.example.com/pixel.png" />'
    result = sanitise_reply(text)
    assert "tracker.example.com" not in result
    assert "<img" not in result


def test_mixed_reply_ibm_kept_other_stripped():
    text = (
        "Visit [IBM Cloud](https://www.ibm.com/cloud) or "
        "[other](https://other.example.com)."
    )
    result = sanitise_reply(text)
    assert "ibm.com/cloud" in result
    assert "other.example.com" not in result
    assert "other" in result  # label survives


def test_bare_non_ibm_url_removed():
    text = "More info at https://phishing.example.com/page."
    result = sanitise_reply(text)
    assert "phishing.example.com" not in result
