from app.widget import gallery_attrs, is_legacy, register_widget, render, shortcode_filter_suppressed, visual_mode


def test_widget_compatibility_rules():
    # covers: R2
    assert is_legacy({"filter": "content", "text": "hello"}) is False
    assert is_legacy({"text": "<p>hello</p>"}) is True
    assert is_legacy({"text": "<strong>hello</strong>"}) is False
    assert is_legacy({"text": "<a href=\"x\">ok</a>"}) is False
    # covers: R3
    assert gallery_attrs({}) == {"id": -1}
    assert gallery_attrs({"include": "4"}) == {"include": "4"}
    # covers: R4
    instance = {"filter": "content", "text": "x"}
    assert visual_mode(instance) and instance == {"filter": True, "text": "x", "visual": True}
    # covers: R7, R8, R9
    assert render({"text": "<video controls></video>"}, title_filter=lambda x: x + "!")["title"] == "!"
    assert 'style="max-width:100%;"' in render({"text": "<video controls></video>"})["text"]
    assert render({"text": "first\n\nsecond", "filter": "text"})["text"] == "<p>first</p>\n\n<p>second</p>"
    assert render({"text": "<video style=\"color:red\"></video>"})["text"] == '<video style="color:red;max-width:100%;"></video>'
    assert render({"text": "[x]", "filter": "text"}, shortcode_filter=lambda x: x + "!")["text"] == "<p>[x]!</p>"
    assert render({"text": "[x]", "filter": "text"}, shortcode_filter=lambda x: x + "!", shortcode_filter_present=True)["text"] == "<p>[x]</p>"


def test_registration_filter_restoration_and_context():
    # covers: R1
    events, state = [], {}
    register_widget(lambda: events.append("parent"), lambda: events.append("hooks"), lambda: events.append("preview"), True, state)
    register_widget(lambda: events.append("parent"), lambda: events.append("hooks"), lambda: events.append("preview"), False, state)
    assert events == ["parent", "hooks", "preview", "parent"]
    # covers: R5
    filters = {"widget_text": {12: ["do_shortcode"]}}
    with shortcode_filter_suppressed(filters):
        assert filters["widget_text"][12] == []
    assert filters["widget_text"][12] == ["do_shortcode"]
    # covers: R6
    context, guards = {"post": "old"}, []
    render({"text": "x", "filter": "content"}, context=context, queried_object="post", singular=True,
           gallery_guard=guards.append)
    assert context["post"] == "old" and guards == [True, False]


def test_visual_filter_order_and_media_existing_width():
    # covers: R8, R9
    seen = []
    result = render({"text": "raw", "visual": True, "filter": True}, text_filter=lambda x: x + "!",
                    content_filter=lambda x: seen.append(x) or x,
                    shortcode_filter=lambda x: x + "?", shortcode_filter_present=True)
    assert seen == ["raw!"] and result["text"] == "raw!"
    assert render({"text": '<iframe style="max-width:50%"></iframe>'})["text"] == '<iframe style="max-width:50%"></iframe>'
