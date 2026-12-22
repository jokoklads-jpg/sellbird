

# ── German sites: Impressum, Inhaber, Geschäftsführer ────────────────────

from sellbird.collectors import people as _de_people


def test_impressum_label_and_name_on_one_line():
    html = """<h1>Impressum</h1><p>Malerbetrieb Beispiel<br>Musterstraße 1<br>12345 Musterstadt</p>
    <p>Inhaber: Jürgen Weißmüller<br>Telefon: 01234 56789</p>"""
    found = _de_people.people_from_impressum(html)
    assert [(p["first_name"], p["last_name"], p["title"], p["owner"]) for p in found] == [
        ("Jürgen", "Weißmüller", "Inhaber", True)]


def test_impressum_label_with_name_on_the_next_line_and_academic_title():
    html = "<p>Praxisinhaberin:</p><p>Dr. med. dent. Anna Beispiel</p><p>Zahnärztin</p>"
    found = _de_people.people_from_impressum(html)
    assert [(p["first_name"], p["last_name"], p["title"]) for p in found] == [
        ("Anna", "Beispiel", "Praxisinhaberin")]


def test_impressum_vertreten_durch_and_two_managing_directors():
    html = ("<p>Beispiel Haustechnik GmbH</p>"
            "<p>Vertreten durch die Geschäftsführer: Max Mustermann und Erika Musterfrau</p>"
            "<p>Registergericht: Amtsgericht Musterstadt</p>")
    found = _de_people.people_from_impressum(html)
    assert [(p["first_name"], p["title"]) for p in found] == [
        ("Max", "Geschäftsführer"), ("Erika", "Geschäftsführer")]


def test_inh_abbreviation_and_name_with_role_in_brackets():
    assert [(p["first_name"], p["last_name"]) for p in _de_people.people_from_impressum(
        "<p>Elektro Beispiel e.K., Inh. Tobias Beispielmann</p>")] == [("Tobias", "Beispielmann")]
    assert [p["title"] for p in _de_people.people_from_impressum(
        "<p>Klaus Beispiel (Geschäftsführer)</p>")] == ["Geschäftsführer"]


def test_impressum_ignores_privacy_policy_sentences():
    html = "<p>Inhaber der Website ist die im Impressum genannte Stelle.</p>"
    assert _de_people.people_from_impressum(html) == []


def test_german_owner_titles_rank_and_match_the_icp():
    assert _de_people.is_owner_title("Inhaberin")
    assert _de_people.is_owner_title("Geschäftsführer")
    assert _de_people.is_owner_title("Praxisinhaber")
    assert not _de_people.is_owner_title("Stellvertretende Geschäftsführerin")
    assert not _de_people.is_owner_title("Ehemaliger Inhaber")
    assert _de_people.owner_rank("Inhaber") == 100
    assert _de_people.title_matches("Geschäftsführerin", ["Inhaber"])
    assert _de_people.title_matches("Praxisinhaberin", ["Praxisinhaber"])


def test_find_people_picks_the_impressum_owner():
    pages = [("https://malerbetrieb-beispiel.example/impressum",
              "<p>Angaben gemäß § 5 DDG</p><p>Inhaber: Jürgen Beispiel</p>")]
    found = _de_people.find_people(pages, "malerbetrieb-beispiel.example", "Malerbetrieb Beispiel")
    assert found and found[0]["first_name"] == "Jürgen" and found[0]["owner"]


def test_menu_links_follow_impressum_and_ueber_uns():
    html = ('<a href="/leistungen">Leistungen</a><a href="/ueber-uns">Über uns</a>'
            '<a href="/impressum">Impressum</a><a href="/kontakt">Kontakt</a>')
    links = _de_people.menu_links(html, "https://beispiel.example/")
    assert links[:2] == ["https://beispiel.example/impressum", "https://beispiel.example/ueber-uns"]
    assert "https://beispiel.example/leistungen" not in links
