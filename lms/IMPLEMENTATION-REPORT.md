# Swarnank Course LMS: implementation report (19 Dec 2026)

## Audit (what already existed, and what was reused)
| Need | Existing | Decision |
|---|---|---|
| Courses, price, publish, thumbnail, duration | `courses` (thumbnail_url, duration_text, validity_days) + admin Courses page | Reused as is |
| Enrollment / payment | `enrollments`, `payments`, `courseAccess()` / `ownershipFor()` | Not touched. All new access checks call `courseAccess()` |
| Lectures | `course_videos` (section = subject name, youtube_url / video_url / pdf_url) | Extended with new columns |
| Watch progress / resume | `lecture_progress` + `/api/student/progress` + `LecturePlayer` | Reused. Completion % is now configurable |
| Classes | `live_classes` + admin `/api/live-classes` | Extended with new columns |
| Notifications | `notifications` + `notify()` | Reused |
| Test engine | `test_papers` / `test_attempts` / `canSitPaper()` | Engine unchanged. Added one access rule for lecture tests |

## Database: migration 33 (`lms/migration-33-course-lms.sql`, already applied)
- **New table `course_subjects`**
  - Columns: course_id → courses, name, description, thumbnail_url, order_number, is_enabled.
  - UNIQUE (course_id, name).
- **New columns on `course_videos`**
  - `subject_id` → course_subjects
  - `description`, `thumbnail_url`, `faculty_name`
  - `is_published`, `is_free_demo`
  - `test_paper_id` → test_papers
  - `pdfs` (jsonb list)
- **Trigger on `course_videos`**: a lecture saved with only a section name (the old teacher pages) is linked to the matching subject, which is created if missing.
- **Backfill**: all 30 existing lectures were mapped to 6 subjects. 0 were left unlinked.
- **New columns on `live_classes`**
  - `subject_id`, `topic`, `class_type` (live / offline / recorded), `status` (scheduled / cancelled)
  - `location`, `recording_video_id`, `updated_at`
  - Indexes added.
- **RLS**: on for all tables, with no policies. Only the server (service role) reads or writes. Enrollment and free-demo checks run on the server. This is the same pattern as the rest of the site.
- **Existing data**: nothing deleted. No enrollments, tests, questions, answer keys or materials were changed.

## Website (pub)
- `lib/courseLms.ts`: one set of rules.
  - Subjects and lectures: only published lectures, only enabled subjects.
  - **FREE DEMO per subject**: the lecture the admin chose, otherwise the first one.
  - `hasFullAccess` is true for an enrolled student or the course's teacher.
  - Locked lectures never carry a video link, PDF or test.
  - Completion threshold comes from `site_content.lecture_complete_percent`, default 90.
- `GET /api/course/curriculum?course_id=` (public)
  - Returns subjects, lectures, FREE / LOCKED flags and the student's progress.
  - Enrolled students also get PDFs and lecture tests with attempts, highest and latest score.
- `GET /api/course/lecture?id=`
  - Free demo is open to anyone, even without login (video and PDF only, no test).
  - Enrolled students get everything.
  - Otherwise returns 403 with an Enroll prompt.
  - Includes previous / next with a lock flag on each.
- `GET /api/student/schedule`
  - Classes for enrolled courses only.
  - Status (upcoming / live / completed / cancelled) is computed on the server.
  - The Join link only opens from 15 minutes before the class until it ends.
- Changed files:
  - `/api/video-url`: an uploaded free-demo video now plays without enrollment.
  - `/api/student/progress`: demo progress is saved, and completion uses the configurable %.
  - `lib/testAccess.ts`: a test attached to a lecture is allowed only for students enrolled in that course.
- Pages:
  - `/learn/[id]`: lecture page with the player (play / pause, fullscreen, speed, volume, resume, auto-save), Attempt Test, PDFs (preview / download, several allowed), Previous / Next / Back to Subject.
  - `/student/course/[id]`: Course Dashboard with tabs Overview, Schedule (daily / weekly / calendar / list), Videos (subjects, lectures, progress), Study Materials, Tests, My Progress.
  - `/courses/[id]`: new "Course content" section (all subjects, FREE DEMO, LOCKED, Enroll).
  - Student dashboard: new **TODAY'S CLASSES** section (all enrolled courses, Join Class, location).
- New components: `components/course/CourseCurriculum.tsx`, `CourseSchedule.tsx` (with TodayClasses), `PublicCurriculum.tsx`.

## Admin (adm)
- Courses list → **Manage** button → Course Manager (`/courses/[id]/lectures`):
  - **Subjects & Lectures**
    - Subjects: add, rename, description, thumbnail (upload), enable / disable, reorder, delete when empty.
    - Lectures: add / edit (YouTube link, thumbnail, description, faculty, duration, subject, publish, FREE DEMO, test search and attach, several PDFs by upload or link), reorder, "Make FREE", delete with backup in the log.
  - **Schedule**
    - Add / edit classes: date, IST time, duration, subject, topic, faculty, type, live link, offline location.
    - Cancel a class.
    - After a class, publish the recorded lecture.
  - **Student Preview**: how a non-buyer sees the course (FREE / locked), plus a link to the website.
- APIs:
  - New: `/api/course-subjects`, `/api/course-lectures` (GET / POST / PATCH / DELETE), `/api/test-search`.
  - Extended: `/api/live-classes`, with notifications on new class, time change, cancellation and recording.
- Course create, edit, thumbnail, duration and publish stay on the existing Courses page.

## Tests run
- Website: 56/56 test files pass, including the new `tests/courselms.test.mts`. It checks:
  - free demo per subject (the default and the admin's choice),
  - locked lectures carry no video or PDF,
  - unpublished lectures and disabled subjects stay hidden,
  - a lecture test is refused without enrollment.
- Website and admin production builds both pass. Typecheck is clean.
- `/learn` was rendered in a browser (desktop 1280 and mobile 390) with mock data, in free-demo and locked states:
  - content is correct,
  - no horizontal scroll,
  - no JS errors.
- **Not run here**: the live end-to-end payment → enrollment → dashboard flow and real video playback. The sandbox cannot reach the live database. Check these after deploy (checklist below).

## After deploy: manual checklist
1. Admin → Courses → Manage on a course → add 2 subjects and 3 lectures each.
2. Open the course on the website without logging in: subjects show, Lecture 01 is FREE and plays, Lecture 02 is LOCKED with Enroll.
3. Log in as a student with an active enrollment: all lectures play, the PDF opens, Attempt Test opens.
4. Admin → Schedule → add a class for today: it shows under TODAY'S CLASSES. Change the time, then cancel it: the dashboard updates.
5. Play a lecture, leave halfway and reopen: it resumes. Watch about 90%: it shows Complete.

## Known limits
- Admin videos are YouTube (Unlisted) links. Uploading a video file is only possible from the teacher's private upload. The admin upload bucket is public, so admin video upload was left out deliberately.
- PDFs uploaded through admin sit in the public uploads bucket. The site only shows the link to students with access, but the file URL itself is not secret (same as before).
- Notifications are in-app. There is no SMS or push.
