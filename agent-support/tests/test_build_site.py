from __future__ import annotations

import importlib.util
import html
import json
import tempfile
import re
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "build_site.py"
)
SPEC = importlib.util.spec_from_file_location("build_site", SCRIPT)
assert SPEC and SPEC.loader
build_site = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_site)


SITE = {
    "name": "AIML Quant",
    "name_ko": "AI·ML·Quant",
    "space_ko": "스터디",
    "repository": "restful3/aimlquant",
    "pages_url": "https://restful3.github.io/aimlquant/",
    "landing_url": "https://restful3.github.io/",
    "youtube_channel_id": "UCFCw_lSFRhco6h25cXiFecw",
    "youtube_handle": "@aimlquant",
    "youtube_url": "https://www.youtube.com/@aimlquant",
    "kakao_openchat_url": "https://open.kakao.com/o/gtYt0KGi",
    "contact_email": "restful3@gmail.com",
    "materials_repository": "aimlquant/study-materials",
}
STUDIES = [
    {
        "id": "machine-trading-2026",
        "track": "quant",
        "slug": "machine-trading",
        "title": "Machine Trading",
        "title_ko": "머신 트레이딩",
        "description_ko": "알고리즘 트레이딩을 재현 실험과 함께 학습합니다.",
        "status": "active",
        "start_date": "2026-07-25",
        "end_date": "2026-09-12",
        "weekday": "saturday",
        "start_time": "08:00",
        "end_time": "10:00",
        "timezone": "Asia/Seoul",
        "venue": "Webex",
        "planned_chapters": ["Chapter 2"],
        "materials_path": "materials/quant/active/machine-trading",
        "archive_path": "materials/quant/archive/machine-trading",
        "presentation_path": "html/studies/machine-trading",
        "source_repository": "https://github.com/restful3/ml4t",
        "source_commit": "2f7e3801e088ab50f9cd9181f725477443cf8e47",
        "book": {
            "title": "Machine Trading",
            "authors": ["Ernest P. Chan"],
            "publisher": "Wiley",
            "year": "2017",
            "isbn13": "9781119219606",
            "language_ko": "영어",
            "summary_ko": "정량 전략을 하나씩 구현하며 알고리즘 트레이딩을 익힌다.",
            "store_label": "Amazon",
            "store_url": "https://www.amazon.com/dp/1119219604",
            "publisher_url": "https://www.wiley.com/example",
        },
    }
]


class SiteRenderingTest(unittest.TestCase):
    def test_reference_video_does_not_replace_recording_or_promote_status(self):
        session = {
            "id": "2026-08-01-machine-trading-ch02", "study_id": "machine-trading-2026",
            "date": "2026-08-01", "title": "Chapter 2", "presenters": [],
            "chapters": ["Chapter 2"], "status": "materials-published", "artifacts": [],
            "reference_videos": [{"status": "public", "youtube_video_id": "123456789ab",
                                  "title": "참고 <해설>", "description": "AI 학습 보조"}],
        }
        files = build_site.render_files(SITE, STUDIES, [session])
        page = files[Path("sessions") / session["id"] / "index.html"]
        self.assertIn("참고 해설 영상", page)
        self.assertIn("참고 &lt;해설&gt;", page)
        self.assertIn("https://www.youtube.com/embed/123456789ab", page)
        self.assertIn("영상 준비 중", page)
        catalog = json.loads(files[Path("data/catalog.json")])["sessions"][0]
        self.assertEqual(catalog["status"], "materials-published")
        self.assertNotIn("youtube_video_id", catalog)
        self.assertEqual(catalog["reference_videos"], session["reference_videos"])

    def test_pages_share_the_presentation_visual_identity(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "Chapter 2. 팩터 모델",
            "presenters": ["발표자"],
            "chapters": ["Chapter 2"],
            "status": "materials-published",
            "artifacts": [
                {
                    "kind": "slides",
                    "label": "발표자료",
                    "url": "studies/machine-trading/presentations/ch02/",
                }
            ],
        }

        files = build_site.render_files(SITE, STUDIES, [session])
        root_page = files[Path("index.html")]
        study_page = files[
            Path("studies") / "machine-trading" / "index.html"
        ]
        session_page = files[
            Path("sessions")
            / "2026-08-01-machine-trading-ch02"
            / "index.html"
        ]

        for rendered in (root_page, study_page, session_page):
            with self.subTest(page=rendered[:80]):
                self.assertIn('<html lang="ko" class="theme-light">', rendered)
                self.assertIn("AIML Quant", rendered)
        self.assertIn("OPEN STUDY ARCHIVE", root_page)
        self.assertIn('<div class="brand">', root_page)
        self.assertIn("STUDY MATERIALS", study_page)
        self.assertIn("SESSION ARCHIVE", session_page)

    def test_materials_are_published_before_video(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "Chapter 2. 팩터 모델",
            "presenters": ["발표자"],
            "chapters": ["Chapter 2"],
            "status": "materials-published",
            "artifacts": [
                {
                    "kind": "slides",
                    "label": "발표자료",
                    "url": "studies/machine-trading/presentations/ch02/",
                }
            ],
        }

        files = build_site.render_files(SITE, STUDIES, [session])
        page = files[
            Path("sessions")
            / "2026-08-01-machine-trading-ch02"
            / "index.html"
        ]

        self.assertIn("영상 준비 중", page)
        self.assertIn("발표자료", page)
        self.assertNotIn("youtube.com/embed/", page)

    def test_optional_session_brief_is_rendered_as_discussion_context(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "다음 스터디 운영 논의",
            "presenters": ["참석자 전원"],
            "chapters": [],
            "status": "materials-published",
            "summary": "교재의 범위와 완주 방식을 함께 결정합니다.",
            "discussion_points": [
                "세 운영안을 비교합니다.",
                "실행 깊이와 역할을 정합니다.",
            ],
            "artifacts": [],
        }

        files = build_site.render_files(SITE, STUDIES, [session])
        page = files[
            Path("sessions")
            / "2026-08-01-machine-trading-ch02"
            / "index.html"
        ]

        self.assertIn("논의 안내", page)
        self.assertIn("교재의 범위와 완주 방식을", page)
        self.assertIn('class="session-discussion-points"', page)
        self.assertIn("세 운영안을 비교합니다.", page)

    def test_chapter_summary_without_discussion_has_learning_context(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "Chapter 2. 팩터 모델",
            "presenters": ["태영"],
            "chapters": ["Chapter 2"],
            "status": "materials-published",
            "summary": "팩터 노출의 의미와 측정 방법을 설명합니다.",
            "artifacts": [],
        }
        page = build_site.render_files(SITE, STUDIES, [session])[
            Path("sessions/2026-08-01-machine-trading-ch02/index.html")
        ]
        self.assertIn("이번 회차에서 배울 것", page)
        self.assertNotIn("함께 결정할 것", page)
        self.assertNotIn('class="session-discussion-points"', page)
        self.assertTrue(all(line == line.rstrip() for line in page.splitlines()))

    def test_schedule_and_presenter_are_visible_in_lists_and_catalog(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "Chapter 2. 팩터 모델",
            "presenters": ["종훈"],
            "chapters": ["Chapter 2"],
            "status": "scheduled",
            "meeting_url": (
                "https://lgehq.webex.com/lgehq-en/j.php?"
                "MTID=m04f313dbbe685507858e50181ce261a7"
            ),
            "artifacts": [],
        }

        files = build_site.render_files(SITE, STUDIES, [session])
        root_page = files[Path("index.html")]
        study_page = files[
            Path("studies") / "machine-trading" / "index.html"
        ]
        catalog = json.loads(files[Path("data") / "catalog.json"])

        self.assertIn("전체 스터디 일정", root_page)
        self.assertIn('class="root-schedules"', root_page)
        self.assertIn('class="schedule-presenter"', root_page)
        self.assertIn("종훈", root_page)
        self.assertIn(session["meeting_url"], root_page)
        self.assertIn("08:00–10:00 · Webex", root_page)
        self.assertIn("매주 토요일 08:00–10:00 · Webex", study_page)
        self.assertIn("전체 일정", study_page)
        self.assertIn('<section id="schedule">', study_page)
        self.assertIn('class="schedule-board"', study_page)
        self.assertIn("Webex 접속 ↗", study_page)
        self.assertIn(session["meeting_url"], study_page)
        self.assertEqual(catalog["sessions"][0]["presenters"], ["종훈"])
        self.assertEqual(catalog["sessions"][0]["chapters"], ["Chapter 2"])
        self.assertEqual(
            catalog["sessions"][0]["meeting_url"],
            session["meeting_url"],
        )

    def test_scheduled_page_does_not_claim_materials_are_published(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "Chapter 2. 팩터 모델",
            "presenters": [],
            "chapters": ["Chapter 2"],
            "status": "scheduled",
            "artifacts": [],
        }

        files = build_site.render_files(SITE, STUDIES, [session])
        page = files[
            Path("sessions")
            / "2026-08-01-machine-trading-ch02"
            / "index.html"
        ]

        self.assertIn("일정 등록", page)
        self.assertIn("발표: 미정", page)
        self.assertNotIn("교안을 먼저 공개했습니다", page)

    def test_public_video_adds_embed_and_backlink_catalog(self) -> None:
        session = {
            "id": "2026-08-01-machine-trading-ch02",
            "study_id": "machine-trading-2026",
            "date": "2026-08-01",
            "title": "Chapter 2. 팩터 모델",
            "presenters": ["발표자"],
            "chapters": ["Chapter 2"],
            "status": "video-public",
            "artifacts": [
                {
                    "kind": "slides",
                    "label": "발표자료",
                    "url": "studies/machine-trading/presentations/ch02/",
                }
            ],
            "youtube_video_id": "123456789ab",
        }

        files = build_site.render_files(SITE, STUDIES, [session])
        page = files[
            Path("sessions")
            / "2026-08-01-machine-trading-ch02"
            / "index.html"
        ]
        root_page = files[Path("index.html")]
        study_page = files[
            Path("studies") / "machine-trading" / "index.html"
        ]
        catalog = json.loads(files[Path("data") / "catalog.json"])

        self.assertIn(
            "https://www.youtube.com/embed/123456789ab",
            page,
        )
        self.assertIn("최근 공개 영상", root_page)
        self.assertIn(
            "https://www.youtube.com/embed/123456789ab",
            root_page,
        )
        self.assertIn('class="home-video-grid"', root_page)
        self.assertIn('loading="lazy"', root_page)
        self.assertIn("최근 공개 영상", study_page)
        self.assertIn(
            "https://www.youtube.com/embed/123456789ab",
            study_page,
        )
        self.assertIn(
            'href="../../sessions/2026-08-01-machine-trading-ch02/"',
            study_page,
        )
        self.assertEqual(
            catalog["sessions"][0]["page_url"],
            (
                "https://restful3.github.io/aimlquant/"
                "sessions/2026-08-01-machine-trading-ch02/"
            ),
        )
        self.assertEqual(
            catalog["sessions"][0]["youtube_url"],
            "https://www.youtube.com/watch?v=123456789ab",
        )


class LifecycleValidationTest(unittest.TestCase):
    def write_metadata(
        self,
        root: Path,
        status: str,
        video_line: str,
    ) -> tuple[Path, Path, Path]:
        site = root / "site.toml"
        studies = root / "studies.toml"
        sessions = root / "sessions.toml"
        site.write_text(
            """
schema_version = 1
[site]
name = "AIML Quant"
name_ko = "AI·ML·Quant"
space_ko = "스터디"
repository = "restful3/aimlquant"
pages_url = "https://restful3.github.io/aimlquant/"
landing_url = "https://restful3.github.io/"
youtube_channel_id = "UCFCw_lSFRhco6h25cXiFecw"
youtube_handle = "@aimlquant"
youtube_url = "https://www.youtube.com/@aimlquant"
kakao_openchat_url = "https://open.kakao.com/o/gtYt0KGi"
contact_email = "restful3@gmail.com"
materials_repository = "aimlquant/study-materials"
""",
            encoding="utf-8",
        )
        studies.write_text(
            """
schema_version = 1
[[studies]]
id = "machine-trading-2026"
track = "quant"
slug = "machine-trading"
title = "Machine Trading"
title_ko = "머신 트레이딩"
description_ko = "알고리즘 트레이딩을 재현 실험과 함께 학습합니다."
status = "active"
start_date = "2026-07-25"
end_date = "2026-09-12"
weekday = "saturday"
start_time = "08:00"
end_time = "10:00"
timezone = "Asia/Seoul"
venue = "Webex"
planned_chapters = ["Chapter 2"]
materials_path = "materials/quant/active/machine-trading"
archive_path = "materials/quant/archive/machine-trading"
presentation_path = "html/studies/machine-trading"
source_repository = "https://github.com/restful3/ml4t"
source_commit = "2f7e3801e088ab50f9cd9181f725477443cf8e47"

[studies.book]
title = "Machine Trading"
authors = ["Ernest P. Chan"]
publisher = "Wiley"
year = "2017"
isbn13 = "9781119219606"
language_ko = "영어"
summary_ko = "정량 전략을 하나씩 구현하며 알고리즘 트레이딩을 익힌다."
store_label = "Amazon"
store_url = "https://www.amazon.com/dp/1119219604"
publisher_url = "https://www.wiley.com/example"
""",
            encoding="utf-8",
        )
        sessions.write_text(
            f"""
schema_version = 1
[[sessions]]
id = "2026-08-01-machine-trading-ch02"
study_id = "machine-trading-2026"
date = "2026-08-01"
title = "Chapter 2"
presenters = ["발표자"]
chapters = ["Chapter 2"]
status = "{status}"
artifacts = [
  {{ kind = "slides", label = "발표자료", url = "slides/ch02/" }},
]
{video_line}
""",
            encoding="utf-8",
        )
        return site, studies, sessions

    def test_rescheduled_session_keeps_url_and_renders_override(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(Path(directory), "materials-published", 'url_date = "2026-08-01"\nstart_time = "10:30"\nend_time = "11:30"')
            paths[2].write_text(paths[2].read_text().replace('date = "2026-08-01"\ntitle', 'date = "2026-08-02"\ntitle'))
            site, studies, sessions = build_site.load_model(*paths)
            files = build_site.render_files(site, studies, sessions)
            page = files[Path("sessions/2026-08-01-machine-trading-ch02/index.html")]
            self.assertIn("2026-08-02", page)
            self.assertIn("10:30–11:30", page)
            self.assertIn("10:30–11:30", files[Path("index.html")])

    def test_invalid_time_override_is_rejected(self):
        for override in ['start_time = "25:00"\nend_time = "26:00"', 'start_time = "09:00"', 'start_time = "10:00"\nend_time = "09:00"']:
            with self.subTest(override=override), tempfile.TemporaryDirectory() as directory:
                paths = self.write_metadata(Path(directory), "materials-published", override)
                with self.assertRaisesRegex(ValueError, "time override"):
                    build_site.load_model(*paths)

    def test_cancelled_session_explicitly_renders_cancellation(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(Path(directory), "cancelled", '')
            site, studies, sessions = build_site.load_model(*paths)
            page = build_site.render_files(site, studies, sessions)[Path("sessions/2026-08-01-machine-trading-ch02/index.html")]
            self.assertIn("휴강(취소)", page)

    def test_non_public_status_rejects_video_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "materials-published",
                'youtube_video_id = "123456789ab"',
            )
            with self.assertRaisesRegex(
                ValueError,
                "non-public session must not store",
            ):
                build_site.load_model(*paths)

    def test_unknown_session_kind_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "materials-published",
                'kind = "party"',
            )
            with self.assertRaisesRegex(ValueError, "invalid session kind"):
                build_site.load_model(*paths)

    def test_reference_video_requires_explicit_public_status(self):
        for status in ("private", "unlisted", "public"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                reference = ('reference_videos = [{ title = "참고 해설", '
                             'youtube_video_id = "123456789ab", status = "' + status + '" }]')
                paths = self.write_metadata(Path(directory), "materials-published", reference)
                if status == "public":
                    _, _, sessions = build_site.load_model(*paths)
                    self.assertEqual(sessions[0]["status"], "materials-published")
                else:
                    with self.assertRaisesRegex(ValueError, "reference video requires public"):
                        build_site.load_model(*paths)

    def test_extra_video_requires_explicit_public_status(self):
        for status in ("private", "unlisted", "public"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                extra = ('extra_videos = [{ title = "풀버전", '
                         'youtube_video_id = "123456789ab", status = "' + status + '" }]')
                paths = self.write_metadata(Path(directory), "materials-published", extra)
                if status == "public":
                    build_site.load_model(*paths)
                else:
                    with self.assertRaisesRegex(ValueError, "extra video requires public"):
                        build_site.load_model(*paths)

    def test_public_status_requires_video_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "video-public",
                "",
            )
            with self.assertRaisesRegex(
                ValueError,
                "video-public requires",
            ):
                build_site.load_model(*paths)

    def test_public_video_can_precede_presentation_materials(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory), "video-public",
                'youtube_video_id = "123456789ab"',
            )
            path = paths[2]
            path.write_text(path.read_text().replace(
                'artifacts = [\n  { kind = "slides", label = "발표자료", url = "slides/ch02/" },\n]',
                'artifacts = []',
            ))
            site, studies, sessions = build_site.load_model(*paths)
            self.assertEqual(sessions[0]["artifacts"], [])
            files = build_site.render_files(site, studies, sessions)
            page = files[Path("sessions/2026-08-01-machine-trading-ch02/index.html")]
            self.assertIn("교안 준비 중입니다.", page)
            self.assertIn("https://www.youtube.com/embed/123456789ab", page)

            path.write_text(path.read_text().replace(
                'status = "video-public"', 'status = "materials-published"',
            ).replace('youtube_video_id = "123456789ab"', ''))
            with self.assertRaisesRegex(ValueError, "requires at least one artifact"):
                build_site.load_model(*paths)

    def test_scheduled_session_rejects_published_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "scheduled",
                "",
            )
            with self.assertRaisesRegex(
                ValueError,
                "scheduled session must not publish artifacts",
            ):
                build_site.load_model(*paths)

    def test_meeting_url_requires_a_valid_webex_join_url(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "materials-published",
                'meeting_url = "https://example.com/meeting"',
            )
            with self.assertRaisesRegex(
                ValueError,
                "HTTPS Webex join URL",
            ):
                build_site.load_model(*paths)

    def test_ended_meeting_must_not_publish_a_join_url(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "materials-published",
                "\n".join(
                    [
                        'meeting_status = "ended"',
                        (
                            'meeting_url = "https://lgehq.webex.com/'
                            'lgehq-en/j.php?MTID='
                            'm04f313dbbe685507858e50181ce261a7"'
                        ),
                    ]
                ),
            )
            with self.assertRaisesRegex(
                ValueError,
                "ended meeting must not publish",
            ):
                build_site.load_model(*paths)

    def test_planned_chapters_must_all_have_a_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            paths = self.write_metadata(
                Path(directory),
                "materials-published",
                "",
            )
            studies = paths[1]
            studies.write_text(
                studies.read_text(encoding="utf-8").replace(
                    'planned_chapters = ["Chapter 2"]',
                    'planned_chapters = ["Chapter 1", "Chapter 2"]',
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                ValueError,
                "missing=Chapter 1",
            ):
                build_site.load_model(*paths)


class MaterialsGateTest(unittest.TestCase):
    """교재는 private 저장소로 가므로, 외부 방문자가 404 대신
    참여 안내를 보도록 공개 사이트가 안내 페이지를 제공해야 한다."""

    def test_gate_page_is_generated(self) -> None:
        files = build_site.render_files(SITE, STUDIES, [])

        self.assertIn(Path("materials") / "index.html", files)

    def test_gate_page_invites_participants_without_leaking_the_join_code(
        self,
    ) -> None:
        files = build_site.render_files(SITE, STUDIES, [])
        gate = files[Path("materials") / "index.html"]

        self.assertIn(SITE["kakao_openchat_url"], gate)
        self.assertIn(SITE["contact_email"], gate)
        self.assertIn(SITE["materials_repository"], gate)
        # 참가 암호는 메일로만 안내한다. 공개 산출물에 넣지 않는다.
        self.assertNotIn("참가 코드:", gate)
        self.assertNotIn("암호:", gate)

    def test_gate_page_is_for_every_participant_not_only_presenters(
        self,
    ) -> None:
        files = build_site.render_files(SITE, STUDIES, [])
        gate = files[Path("materials") / "index.html"]

        self.assertIn("참가자", gate)
        self.assertNotIn("발표자 전용", gate)

    def test_site_config_requires_the_new_contact_fields(self) -> None:
        for field in (
            "kakao_openchat_url",
            "contact_email",
            "materials_repository",
        ):
            with self.subTest(field=field):
                broken = dict(SITE)
                broken.pop(field)
                with self.assertRaisesRegex(ValueError, field):
                    build_site.validate_site(broken)

    def test_custom_404_page_is_generated(self) -> None:
        files = build_site.render_files(SITE, STUDIES, [])

        self.assertIn(Path("404.html"), files)


class LandingLinkTest(unittest.TestCase):
    """이 저장소는 조직 랜딩의 하위 공간이다. 루트에서 랜딩으로
    한 번에 돌아갈 수 있어야 방문자가 다른 공간을 찾을 수 있다."""

    def test_root_page_links_back_to_the_landing_page(self) -> None:
        files = build_site.render_files(SITE, STUDIES, [])
        root = files[Path("index.html")]

        self.assertIn(
            f'<a class="back back--home" href="{SITE["landing_url"]}">'
            f'← {SITE["name"]} 홈</a>',
            root,
        )

    def test_root_header_follows_the_landing_format(self) -> None:
        """네 공개 공간이 한 형식으로 읽혀야 한다. 운영 가이드가 기준이다 —
        브랜드 표기, 홈 링크, 제목, 리드 순서. 그 사이에 eyebrow 나
        커버 블록을 끼우지 않는다."""
        files = build_site.render_files(SITE, STUDIES, [])
        header = files[Path("index.html")].split("<section")[0]

        self.assertNotIn("hero", header)
        self.assertNotIn('class="eyebrow"', header)
        for earlier, later in (
            ('class="brand"', 'class="back back--home"'),
            ('class="back back--home"', "<h1>"),
            ("<h1>", 'class="lead"'),
        ):
            self.assertLess(header.index(earlier), header.index(later))

    def test_root_title_and_heading_name_the_space(self) -> None:
        """랜딩은 이 공간을 '스터디' 라고 부른다. 페이지 제목도 같은 이름이어야
        방문자가 어디에 왔는지 안다. 조직 이름은 브랜드 표기가 이미 말한다."""
        files = build_site.render_files(SITE, STUDIES, [])
        root = files[Path("index.html")]

        self.assertIn(f"<h1>{SITE['space_ko']}</h1>", root)
        self.assertIn(
            f"<title>{SITE['space_ko']} · {SITE['name_ko']}</title>", root
        )

    def test_site_config_requires_the_space_name(self) -> None:
        broken = dict(SITE)
        broken.pop("space_ko")

        with self.assertRaisesRegex(ValueError, "space_ko"):
            build_site.validate_site(broken)

    def test_shell_matches_the_landing_width(self) -> None:
        css = (build_site.DEFAULT_OUTPUT / "assets" / "site.css").read_text(encoding="utf-8")

        self.assertIn("width: min(1080px, calc(100% - 48px));", css)

    def test_site_config_requires_the_landing_url(self) -> None:
        broken = dict(SITE)
        broken.pop("landing_url")

        with self.assertRaisesRegex(ValueError, "landing_url"):
            build_site.validate_site(broken)


class RealRegistryTest(unittest.TestCase):
    def test_current_schedule_covers_both_studies(self) -> None:
        _, studies, sessions = build_site.load_model(
            build_site.DEFAULT_SITE_CONFIG,
            build_site.DEFAULT_STUDIES,
            build_site.DEFAULT_SESSIONS,
        )
        counts = {
            study["id"]: sum(
                session["study_id"] == study["id"]
                for session in sessions
            )
            for study in studies
        }

        # 머신 트레이딩은 7개 장으로 종료됐고, 다음 교재 논의 회차는 ML4T 3판
        # 스터디로 옮겨 오리엔테이션(1회)·27개 장·전권 회고와 함께 30회가 된다.
        self.assertEqual(counts["machine-trading-2026"], 7)
        # 11/7 AI/ML 운영회의를 지식 그래프 과정의 마지막 회차로 붙였다.
        self.assertEqual(counts["kg-llm-in-action-2026"], 15)
        self.assertEqual(counts["machine-learning-for-trading-3e-2026"], 30)
        self.assertEqual(counts["cs329z-fall-2026"], 16)
        self.assertEqual(len(sessions), 68)
        status_by_id = {study["id"]: study["status"] for study in studies}
        self.assertEqual(status_by_id["machine-trading-2026"], "archived")
        self.assertEqual(
            status_by_id["machine-learning-for-trading-3e-2026"], "active"
        )

        machine_trading = next(
            study
            for study in studies
            if study["id"] == "machine-trading-2026"
        )
        self.assertNotIn("Chapter 8", machine_trading["planned_chapters"])
        discussion = next(
            session
            for session in sessions
            if session["id"]
            == "2026-09-12-machine-trading-next-study-discussion"
        )
        self.assertEqual(discussion["chapters"], [])
        self.assertEqual(discussion["presenters"], ["참석자 전원"])
        self.assertEqual(str(discussion["date"]), "2026-09-05")
        self.assertEqual(str(discussion["url_date"]), "2026-09-12")
        self.assertEqual(
            discussion["study_id"], "machine-learning-for-trading-3e-2026"
        )

    def test_root_page_lists_every_public_session(self) -> None:
        site, studies, sessions = build_site.load_model(
            build_site.DEFAULT_SITE_CONFIG,
            build_site.DEFAULT_STUDIES,
            build_site.DEFAULT_SESSIONS,
        )
        root_page = build_site.render_files(
            site,
            studies,
            sessions,
        )[Path("index.html")]

        self.assertEqual(root_page.count('class="track-schedule"'), sum(study["status"] == "active" for study in studies))
        # 종료된 교재의 회차는 허브 일정에서 빠지고 교재 페이지에만 남는다.
        active_ids = {
            study["id"] for study in studies if study["status"] == "active"
        }
        for session in sessions:
            if session["study_id"] not in active_ids:
                continue
            if session.get("kind", "study") != "study":
                self.assertNotIn(
                    f'href="sessions/{session["id"]}/"',
                    root_page,
                )
                continue
            self.assertIn(
                f'href="sessions/{session["id"]}/"',
                root_page,
            )

    def test_readme_schedule_matches_public_session_registry(self) -> None:
        site, studies, sessions = build_site.load_model(
            build_site.DEFAULT_SITE_CONFIG,
            build_site.DEFAULT_STUDIES,
            build_site.DEFAULT_SESSIONS,
        )
        study_by_id = {study["id"]: study for study in studies}
        readme_lines = (
            (build_site.REPO_ROOT / "README.md")
            .read_text(encoding="utf-8")
            .splitlines()
        )

        for session in sessions:
            needle = f"/sessions/{session['id']}/"
            matching = [line for line in readme_lines if needle in line]
            self.assertEqual(len(matching), 1, session["id"])
            row = matching[0]
            study = study_by_id[session["study_id"]]
            self.assertIn(str(session["date"]), row)
            self.assertIn(
                f"{session.get('start_time', study['start_time'])}–"
                f"{session.get('end_time', study['end_time'])}",
                row,
            )
            self.assertIn(build_site.presenter_label(session, study), row)
            meeting_url = session.get("meeting_url")
            if meeting_url:
                self.assertIn(meeting_url, row)
            elif build_site.meeting_state(session) == "ended":
                self.assertIn("종료", row)
            elif session["status"] == "cancelled":
                self.assertIn("휴강", row)
            else:
                self.assertIn("추후 공지", row)

        self.assertIn(site["pages_url"], "\n".join(readme_lines))


if __name__ == "__main__":
    unittest.main()


class SourceBookTest(unittest.TestCase):
    """발표자료는 우리가 만들지만 원본은 출판된 책이다. 스터디 페이지가
    무슨 책을 읽는지, 어디서 살 수 있는지 밝혀야 참가 여부를 판단할 수 있다."""

    def test_study_page_shows_the_source_book(self) -> None:
        files = build_site.render_files(SITE, STUDIES, [])
        page = files[Path("studies") / "machine-trading" / "index.html"]
        book = STUDIES[0]["book"]

        self.assertIn('<section id="book">', page)
        self.assertIn(book["title"], page)
        self.assertIn(book["authors"][0], page)
        self.assertIn(book["publisher"], page)
        self.assertIn(book["year"], page)
        self.assertIn(book["isbn13"], page)
        self.assertIn(book["summary_ko"], page)

    def test_study_page_links_to_the_store_and_the_publisher(self) -> None:
        files = build_site.render_files(SITE, STUDIES, [])
        page = files[Path("studies") / "machine-trading" / "index.html"]
        book = STUDIES[0]["book"]

        self.assertIn(book["store_url"], page)
        self.assertIn(book["publisher_url"], page)
        self.assertIn(book["store_label"], page)

    def test_the_book_itself_is_not_distributed(self) -> None:
        """교재 본문은 저작물이다. 공개 페이지가 배포처럼 읽히면 안 된다."""
        files = build_site.render_files(SITE, STUDIES, [])
        page = files[Path("studies") / "machine-trading" / "index.html"]

        self.assertIn("직접 구매", page)

    def test_every_study_must_declare_its_book(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            site, studies, sessions = LifecycleValidationTest().write_metadata(
                root, "scheduled", ""
            )
            text = studies.read_text(encoding="utf-8")
            studies.write_text(
                text[: text.index("[studies.book]")], encoding="utf-8"
            )

            with self.assertRaisesRegex(ValueError, "book"):
                build_site.load_model(site, studies, sessions)


class RealBookRegistryTest(unittest.TestCase):
    def test_all_studies_declare_a_verifiable_book(self) -> None:
        _, studies, _ = build_site.load_model(
            build_site.DEFAULT_SITE_CONFIG,
            build_site.DEFAULT_STUDIES,
            build_site.DEFAULT_SESSIONS,
        )

        active = [study for study in studies if study["status"] == "active"]
        self.assertEqual(len(active), 2)
        books = [study for study in studies if "book" in study]
        self.assertEqual(len(books), 3)
        for study in books:
            with self.subTest(study=study["id"]):
                book = study["book"]
                self.assertRegex(book["isbn13"], r"^97[89]\d{10}$")
                self.assertTrue(book["store_url"].startswith("https://"))
                self.assertTrue(book["publisher_url"].startswith("https://"))

    def test_scheduled_course_keeps_stable_chapter_pages_and_official_resources(self) -> None:
        site, studies, sessions = build_site.load_model(
            build_site.DEFAULT_SITE_CONFIG,
            build_site.DEFAULT_STUDIES,
            build_site.DEFAULT_SESSIONS,
        )
        course = next(study for study in studies if study["id"] == "cs329z-fall-2026")
        scheduled = {row["id"]: row for row in sessions if row["study_id"] == course["id"]}
        quant_dates = {
            str(row["date"]) for row in sessions
            if row["study_id"] == "machine-learning-for-trading-3e-2026"
            and row["kind"] == "study" and row["status"] != "cancelled"
            and course["start_date"] <= str(row["date"]) <= course["end_date"]
        }
        self.assertEqual(len(scheduled), 16)
        # 발표자 사정으로 2장은 12-19(3장과), 4장은 01-09(5장과) 로 옮겨 두 장을 09:00–11:00 에 잇는다(도라 2026-12-12 카톡).
        # 12-19 퀀트 13장은 발표자 사정으로 휴강(날짜 추후, 도라 2026-12-19)이라 AI/ML 만 그날 연다.
        self.assertEqual({str(row["date"]) for row in scheduled.values()}, (quant_dates | {"2026-12-19"}) - {"2026-12-12", "2027-01-02"})
        self.assertTrue({"2026-12-26", "2027-02-06"}.isdisjoint(quant_dates))
        self.assertEqual(max(quant_dates), "2027-04-03")
        files = build_site.render_files(site, studies, sessions)
        path = Path("studies") / course["slug"] / "index.html"
        page = files[path]
        self.assertIn(f'href="studies/{course["slug"]}/"', files[Path("index.html")])
        self.assertIn("일정</dt><dd>매주 토요일 09:00–10:00 · Webex", page)
        self.assertNotIn("ISBN", page)
        self.assertNotIn("<details", page)
        self.assertIn('id="aiml-schedule"', files[Path("index.html")])
        self.assertEqual(page.count('class="schedule-row"'), 16)
        # 정규 강의만 발표한다: 대담(14)과 초청 강의(10·16)는 과정 표에서 빼고, 이미 나간 회차 URL 만 링크 없이 남긴다.
        for unpresented in ("cs329z-ch10", "cs329z-ch14", "cs329z-ch16"):
            self.assertNotIn(unpresented, scheduled)
        # 발표 회차의 장 번호는 1부터 빠짐없이 잇고 Stanford 원 번호는 옆에 둔다(URL 은 원 번호 유지).
        self.assertEqual(course["planned_chapters"], [f"Chapter {n}" for n in range(1, 17)])
        self.assertTrue(scheduled["cs329z-ch11"]["title"].startswith("Chapter 10. "))
        self.assertEqual(scheduled["cs329z-ch21"]["chapters"], ["Chapter 16"])
        self.assertEqual(scheduled["cs329z-ch21"]["source_label"], "Stanford 21강")
        for unpresented in ("cs329z-ch10", "cs329z-ch14", "cs329z-ch16"):
            self.assertNotIn(f"sessions/{unpresented}/", page)
            self.assertIn(Path("sessions") / unpresented / "index.html", files)
        config = course["course"]
        count = 0
        for lecture in config["lectures"]:
            session_id = f'{config["session_prefix"]}-ch{lecture["number"]:02d}'
            if "study_chapter" in lecture:
                self.assertIn(f'href="../../sessions/{session_id}/"', page)
            detail = files[Path("sessions") / session_id / "index.html"]
            self.assertIn("SESSION ARCHIVE", detail)
            if lecture["number"] in {10, 14, 16}:
                self.assertIn("스터디 발표 없음 · AIML", detail)
                self.assertIn("발표: 발표 없음", detail)
                self.assertNotIn(f'href="sessions/{session_id}/"', files[Path("index.html")])
                self.assertNotIn("접속 링크", detail)
            else:
                row = scheduled[session_id]
                slot = f'{row.get("start_time", "09:00")}–{row.get("end_time", "10:00")}'
                self.assertIn(f'{row["date"]} · {slot}', detail)
                if row["status"] == "cancelled":
                    # 초청 강의는 스터디 발표에서 빼고 휴강으로 둔다(페이지 주소는 유지).
                    self.assertIn("발표: 발표 없음", detail)
                    self.assertIn("휴강(취소)", detail)
                else:
                    presenters = row.get("presenters") or ["선착순 모집 중"]
                    self.assertIn(f"발표: {', '.join(presenters)}", detail)
                    if row.get("meeting_url"):
                        self.assertIn(html.escape(row["meeting_url"]), detail)
                        self.assertIn("Webex 접속", detail)
                    elif build_site.meeting_state(row) == "ended":
                        self.assertIn("접속 링크: 종료된 회차", detail)
                        self.assertNotIn("Webex 접속", detail)
                    else:
                        self.assertIn("접속 링크: 추후 공지", detail)
            self.assertIn("<h2>발표자료</h2>", detail)
            self.assertIn("<h2>스터디 영상</h2>", detail)
            embeds = []
            url = lecture.get("official_video_url")
            if url and lecture.get("video_embed_allowed", True):
                embeds.append(url.rsplit("=", 1)[1])
            recording_id = scheduled.get(session_id, {}).get("youtube_video_id")
            if recording_id:
                embeds.append(recording_id)
            self.assertCountEqual(
                re.findall(r'<iframe src="https://www.youtube.com/embed/([^"]+)"', detail),
                embeds,
            )
            self.assertNotIn(f"/blob/main/html/sessions/{session_id}/index.html", detail)
            for reading in lecture.get("readings", []):
                link = 'href="' + build_site.html.escape(reading["url"]) + '"'
                self.assertNotIn(link, page)
                self.assertIn(link, detail)
                count += 1
        chapter_links = [page.index(f'href="../../sessions/cs329z-ch{n}/"') for n in (13, 15, 17)]
        self.assertEqual(chapter_links, sorted(chapter_links))
        self.assertNotIn("cs329z-ch22", page)
        self.assertNotIn(Path("sessions/cs329z-ch22/index.html"), files)
        for number, video_id in (
            (11, "HbgZFwWj4vY"), (12, "y2cwbmOy12U"), (13, "_iVIugwpiUI"),
            (14, "aDHf1r6ZZRA"), (15, "J61-q-mk9y0"), (16, "heiGKFgvJvk"), (17, "svGRZtwuUs4"),
            (20, "kx6314HoVPI"),
            (21, "qGPH0rxoBwE"),
        ):
            detail = files[Path(f"sessions/cs329z-ch{number:02d}/index.html")]
            self.assertIn(f"https://www.youtube.com/watch?v={video_id}", detail)
        self.assertEqual(
            {lecture["number"] for lecture in config["lectures"] if lecture.get("code")},
            {4, 5, 12},
        )
        for lecture in config["lectures"]:
            if code := lecture.get("code"):
                detail = files[Path(f'sessions/cs329z-ch{lecture["number"]:02d}/index.html')]
                self.assertIn(f'/resources/{code["slug"]}"', detail)
                self.assertIn(f'href="{code["original_url"]}"', detail)
        self.assertEqual(count, 57)


class ArchivedStudyRenderingTest(unittest.TestCase):
    """종료된 교재는 허브의 진행 중 목록과 일정에서 빠지고 지난 스터디로 안내된다."""

    def setUp(self) -> None:
        archived = json.loads(json.dumps(STUDIES[0]))
        archived.update(
            status="archived",
            end_date="2026-08-29",
            materials_path=archived["archive_path"],
        )
        active = json.loads(json.dumps(STUDIES[0]))
        active.update(
            id="ml4t-2026",
            slug="machine-learning-for-trading-3e",
            title="Machine Learning for Trading",
            title_ko="트레이딩을 위한 머신러닝",
            start_date="2026-09-05",
            end_date="2027-04-03",
            planned_chapters=["Chapter 1"],
            materials_path="materials/quant/active/machine-learning-for-trading-3e",
            archive_path="materials/quant/archive/machine-learning-for-trading-3e",
            presentation_path="html/studies/machine-learning-for-trading-3e",
        )
        sessions = [
            {
                "id": "2026-08-01-machine-trading-ch02",
                "study_id": "machine-trading-2026",
                "date": "2026-08-01",
                "title": "Chapter 2. 팩터 모델",
                "presenters": ["종훈"],
                "chapters": ["Chapter 2"],
                "status": "scheduled",
                "artifacts": [],
            },
            {
                "id": "2026-09-12-ml4t-ch01",
                "study_id": "ml4t-2026",
                "date": "2026-09-12",
                "title": "Chapter 1. 프로세스가 경쟁 우위다",
                "presenters": ["태영"],
                "chapters": ["Chapter 1"],
                "status": "scheduled",
                "artifacts": [],
            },
        ]
        self.files = build_site.render_files(SITE, [archived, active], sessions)
        self.root = self.files[Path("index.html")]

    def section(self, marker: str) -> str:
        self.assertIn(marker, self.root)
        return self.root.split(marker, 1)[1].split("</section>", 1)[0]

    def test_root_hides_archived_study_from_active_cards_and_schedules(self) -> None:
        active_cards = self.section("<h2>진행 중인 스터디</h2>")
        self.assertIn('href="studies/machine-learning-for-trading-3e/"', active_cards)
        self.assertNotIn('href="studies/machine-trading/"', active_cards)
        self.assertEqual(self.root.count('class="track-schedule"'), 1)
        self.assertIn('href="sessions/2026-09-12-ml4t-ch01/"', self.root)
        schedule = self.section('<section id="schedule">')
        self.assertNotIn("machine-trading-ch02", schedule)

    def test_root_lists_archived_study_under_archive_section(self) -> None:
        archive = self.section('<section id="archive">')
        self.assertIn("지난 스터디", self.root)
        self.assertIn('href="studies/machine-trading/"', archive)
        self.assertIn("종료", archive)
        self.assertIn("2026-07-25–2026-08-29", archive)
        self.assertIn('href="#archive"', self.root)

    def test_archive_section_is_omitted_without_archived_studies(self) -> None:
        files = build_site.render_files(SITE, STUDIES, [])
        root = files[Path("index.html")]
        self.assertNotIn('id="archive"', root)
        self.assertNotIn('href="#archive"', root)

    def test_archived_study_page_shows_ended_notice(self) -> None:
        archived_page = self.files[Path("studies") / "machine-trading" / "index.html"]
        active_page = self.files[
            Path("studies") / "machine-learning-for-trading-3e" / "index.html"
        ]
        self.assertIn("study-status--archived", archived_page)
        self.assertIn("종료된 스터디", archived_page)
        self.assertNotIn("study-status--archived", active_page)


class OperationsSessionRenderingTest(unittest.TestCase):
    """운영 회차(kind = operations)는 교재 일정에서 빠지고 허브의 운영 기록에 실린다."""

    def setUp(self) -> None:
        self.sessions = [
            {
                "id": "2026-08-01-machine-trading-ch02",
                "study_id": "machine-trading-2026",
                "date": "2026-08-01",
                "title": "Chapter 2. 팩터 모델",
                "presenters": ["종훈"],
                "chapters": ["Chapter 2"],
                "status": "scheduled",
                "kind": "study",
                "artifacts": [],
            },
            {
                "id": "2026-08-08-machine-trading-next-study-discussion",
                "study_id": "machine-trading-2026",
                "date": "2026-08-08",
                "title": "다음 교재·스터디 운영 논의",
                "presenters": ["참석자 전원"],
                "chapters": [],
                "status": "video-public",
                "kind": "operations",
                "meeting_status": "ended",
                "youtube_video_id": "SgWvSZfn65Y",
                "artifacts": [],
            },
        ]
        self.files = build_site.render_files(SITE, STUDIES, self.sessions)
        self.root = self.files[Path("index.html")]
        self.study_page = self.files[
            Path("studies") / "machine-trading" / "index.html"
        ]

    def test_operations_session_leaves_study_schedules(self) -> None:
        study_schedule = self.study_page.split('<section id="schedule">')[1]
        self.assertIn("machine-trading-ch02", study_schedule)
        self.assertNotIn("next-study-discussion", study_schedule)
        hub_schedule = self.root.split('<section id="schedule">')[1].split(
            "</section>", 1
        )[0]
        self.assertIn("machine-trading-ch02", hub_schedule)
        self.assertNotIn("next-study-discussion", hub_schedule)

    def test_hub_links_to_the_operations_space_instead_of_listing(self) -> None:
        # 운영 기록의 정본은 조직 운영 페이지다. 허브는 목록을 만들지 않고 링크만 둔다.
        self.assertNotIn('id="operations"', self.root)
        self.assertIn('href="https://restful3.github.io/operations/"', self.root)
        self.assertNotIn("next-study-discussion", self.root)
        # 회차 페이지 자체는 그대로 만들어진다.
        self.assertIn(
            Path("sessions")
            / "2026-08-08-machine-trading-next-study-discussion"
            / "index.html",
            self.files,
        )

    def test_operations_link_is_present_without_operations_sessions(self) -> None:
        files = build_site.render_files(SITE, STUDIES, self.sessions[:1])
        root = files[Path("index.html")]
        self.assertNotIn('id="operations"', root)
        self.assertIn('href="https://restful3.github.io/operations/"', root)
