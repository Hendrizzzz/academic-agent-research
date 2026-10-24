# Google Classroom Reconnaissance

**Investigation date:** 2026-10-25  
**Access mode:** Read-only inspection of the signed-in Brave Classroom session, with targeted read-only Google Drive and Gmail connector checks.  
**Coverage result:** Current-course reconnaissance is broad; historical archive coverage is partial and is described below.

## 1. Executive Summary

The signed-in Classroom home page showed **8 enrolled courses** and **47 archived classes**. I inspected Classwork topics and assignment cards, the Stream, selected assignment detail pages and linked PDFs, the Classroom To-do views, and a sample of submitted work across all eight enrolled courses. Eight current courses contain **48 formal assignment/question cards**: 20 in CFE, 3 in Thesis, 2 in CS413, 9 in CSE15, 5 in CS412, 9 in Special Topics, and none in the Practicum or Boards course. I also inventoried **17 formal cards** in one relevant archived practicum class and found **one actionable essay requirement in a Special Topics Stream post** that is not a formal Classroom assignment.

As of Oct 25, Classroom labels 14 formal items **Missing** across five courses. Four more items are shown as assigned or upcoming: CFE Week 10 (Oct 26), CFE Journal 10 (Oct 30), the CS412 Prelim Quiz (no due date displayed), and the CS412 Midterm Project (Nov 3). The Special Topics one-page essay is due Oct 30 according to a Stream announcement; its Classroom submission status is not visible. The CSE15 final project has a detailed future schedule in a course PDF, but no matching formal assignment card was visible.

Coursework is distributed across several channels: Classwork cards, Stream announcements and comments, PDFs and Word files in linked Drive previews, and one Stream-only task. The selected completed-work records include a CFE photo and DOCX attachment, a team presentation record where the student marked the task turned in after another member uploaded the shared PDF, a Google Forms-based practicum summary with no Classroom attachment, and a CSE15 exam graded 68/100. These records show formats and Classroom actions; they do not establish how the work was created.

The main limits are the connector's inability to resolve Classroom-linked Drive attachments, no recent matching Classroom notification emails in the connected Gmail search, inconsistent To-do versus assignment-detail status for one CSE15 exam, and the fact that only one of the 47 archived classes was sampled for assignments. Accordingly, this is **complete for a broad pass over all eight enrolled courses, but partial for historical course assignment history**.

## 2. Investigation Coverage

- **Date and time context:** Investigation performed Oct 25, 2026. Due times below are reproduced as Classroom displayed them. Classroom did not expose a timezone label in the inspected views; Asia/Manila is the workstation timezone, but the account's due-time timezone was not independently confirmed.
- **Courses:** All eight courses in the Enrolled list were checked. The Archived classes view was enumerated and showed 47 entries. The newest/relevant archived CS331 short-term practicum course was sampled at Classwork level; the other 46 archive entries were not task-scanned.
- **Classroom views:** Classwork topics/cards for all eight enrolled courses; course Stream posts and visible comments; Home and To-do Assigned, Missing, and Done views; selected assignment detail pages and the student work/status panel.
- **Supporting sources:** Selected Classroom-linked PDFs and a DOCX/photo submission were viewed through the signed-in Brave session. A Google Forms link was recorded but not completed or submitted. No social post was opened or interacted with.
- **Drive connector:** Direct-child listings for the eight course Drive folders returned no files. This does not establish that the folders or linked course attachments are empty. A metadata lookup for Classroom-linked PDFs returned 404, while the same files rendered in the signed-in browser.
- **Gmail:** Read-only search for `from:(classroom-noreply@google.com) newer_than:90d` and `{classroom.google.com "Google Classroom"} newer_than:90d -in:spam -in:trash` returned no messages. This is evidence only about those scoped searches through the connected Gmail account.
- **Privacy scope:** I did not include the user's email address, private reflection text, teammate names from a private comment, or unrelated account contents. Submission examples are summarized by format and Classroom status.

## 3. Course Inventory

“Enrolled” means the course appeared in Classroom's Enrolled list; it does not guarantee current teaching activity. “Archived” is based on the Archived classes view.

| Course | State in Classroom | Teacher shown | Course URL | Inspection note |
|---|---|---|---|---|
| CS 331 Practicum (Pre-Deployment - Short Term 2026) | Enrolled; no work visible | Randy Domantay | [Course](https://classroom.google.com/u/3/c/ODQyMTA3MDc3NDE2) | Classwork and Stream appeared empty. |
| CS THESIS (CS 411) | Enrolled | Josephine Dela Cruz | [Course](https://classroom.google.com/u/3/c/ODc0NjY2NDMyNTMw) | Three assignments, materials, and research-seminar announcements. |
| CFE 106A_9707_SAMCIS PONGOD_TUESDAY_04:30-06:00 PM | Enrolled | David Anthony Pongod | [Course](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx) | Ten journals, nine weekly involvement items, and Personal Assessment 1. |
| CS 413 - PROFESSIONAL PRACTICE AND CYBERETHICS (9710 MTH) | Enrolled | Maria Teresa Puhawan | [Course](https://classroom.google.com/u/3/c/ODcyMjE3MjE4MTU2) | Two formal assignments plus case-analysis and group-project materials. |
| CIS-1-9711-CSE 15 | Enrolled | Beverly Estepany Ferrer | [Course](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1) | Nine formal cards; final-project guide and frequent schedule announcements. |
| CIS-1-9709-CS412 | Enrolled | Randy Domantay | [Course](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3) | Five formal cards; group project PDF and several Stream updates. |
| CIS-1-9712-CSE 30 - Special Topics 1 | Enrolled | Dalos Miguel | [Course](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz) | Nine formal cards, an additional Stream-only essay, NLP group project. |
| CIS - CS - BOARDS AY 2025-2026 | Enrolled | Kasima Rose Mendoza | [Course](https://classroom.google.com/u/3/c/NTEzNDI3MzY1MTY5) | No formal assignment cards; older resource materials are present. |

### Archived classes listed

All 47 entries below appeared on the Archived classes page. Only the CS331 short-term course marked **sampled** was inspected at assignment-card level; the rest are course-list inventory entries only.

| Archived course | Course URL |
|---|---|
| CIS-2-9348-CS325 BSCS 3-1 (8:30-10:00 MTh D514) | [Course](https://classroom.google.com/u/3/c/ODM4ODEwMjU0NTYx) |
| 9316 GRIZAL 730-900AM DAILY BSCS (SAMCIS) SAMCIS_DR. MENNA | [Course](https://classroom.google.com/u/3/c/NzgxOTczMjE5MDM2) |
| CIS-3-9318-CS331 Short Term SY 2025-2026 — **sampled** | [Course](https://classroom.google.com/u/3/c/ODY3MTMzNjIzNjk5) |
| CIS-2-9344-CS321 12:00-1:30 WS | [Course](https://classroom.google.com/u/3/c/ODM5MTA4MzY2MDU2) |
| CFE 105B_9349_SAMCIS BROÑOLA (1:30 PM - 3:00 PM - S) D505 | [Course](https://classroom.google.com/u/3/c/ODI0NTQwMjM4MTcx) |
| CIS-2-9347-CS324 10:00 AM - 11:30 AM MTh | [Course](https://classroom.google.com/u/3/c/ODM5NDYxMjc5OTUz) |
| CIS-2-9345-CS322 8:30-9:30 TF (LEC) 10:00-11:30 TF (LAB) | [Course](https://classroom.google.com/u/3/c/ODM5MTA1OTY5MjE3) |
| CIS-2-9346-CS323 MTh 12:00-01:30 (L) / 02:30-03:30 | [Course](https://classroom.google.com/u/3/c/ODM4Nzg0OTcyMTY0) |
| CIS-2026-1-9372-CS311 03:30-04:30 MTh (D515) / 10:00-11:30 TF (D524) | [Course](https://classroom.google.com/u/3/c/Nzk1MjUxMTM1MzU0) |
| CIS-1-9373-CS312-AY2025-2026 | [Course](https://classroom.google.com/u/3/c/Nzc0MTg5MjM0MTc4) |
| CIS-1-9376-CS315 MWF 01:30 PM - 02:30 PM D511 | [Course](https://classroom.google.com/u/3/c/NzkxMzY3NTU3MTAy) |
| CIS-9315-CS231 12:30 PM - 01:30 PM; 01:30 PM - 03:00 PM DAILY | [Course](https://classroom.google.com/u/3/c/Nzg2Mzc0NDM5MDQw) |
| GENTREP 9317 9-10:30 M-S | [Course](https://classroom.google.com/u/3/c/NzgxOTMxMzAyMTg2) |
| NSTP-CWTS 2_7078_D1002 1:30-2:30 AM-DANG-AY-TTHS-SAMCIS | [Course](https://classroom.google.com/u/3/c/NzQ1ODk2NzMyMjY4) |
| CIS-1-9357-CS212 | [Course](https://classroom.google.com/u/3/c/NzAzNTg1OTUyNDQx) |
| CIS-1-9358-CS213 | [Course](https://classroom.google.com/u/3/c/NzAzNTUwNzM5NjEw) |
| CFE 103_9355_SAMCIS MANGIWET_MWF_1:30-2:30 PM | [Course](https://classroom.google.com/u/3/c/NzA0MjU5NjM3MDc5) |
| GSTS (9353) TThS 12:30-1:30 Rm D505 | [Course](https://classroom.google.com/u/3/c/NzA4ODY0NzI5NzM1) |
| CIS-3-9301-CS131-AY2324 | [Course](https://classroom.google.com/u/3/c/NjgwNjMzNzY5MDc2) |
| SAMCIS-2-9321-CS121 1:30-2:30 / MWF D413 | [Course](https://classroom.google.com/u/3/c/NjQ3MTk2OTQ1MjEx) |
| CIS-2-9323A Architecture and Organization 12:30-1:30 TF D412 | [Course](https://classroom.google.com/u/3/c/NjU2NzU2MTI4NjY4) |
| CS-9323B-CS123L MTh 9:00-10:30 | [Course](https://classroom.google.com/u/3/c/NjQ3MTU1MzY4MTk2) |
| 9326 GENVI 10:30-11:30 MWF | [Course](https://classroom.google.com/u/3/c/NjU0OTkyNzAyMzA5) |
| CFE 102_9327_SAMCIS TION - TThS 10:30-11:30 AM | [Course](https://classroom.google.com/u/3/c/NjU0Mzg4Nzk1NzU3) |
| GHIST 9326 TThS BSCS 12:30-1:30 1ST SEM AY 2023-2024 | [Course](https://classroom.google.com/u/3/c/NTIzNDUwNDA4MjQ3) |
| CFE 101_9327_SAMCIS BENIS - MWF 3:30-4:30 | [Course](https://classroom.google.com/u/3/c/NjE4MzkzMTExOTU5) |
| SAMCIS - 9323 - CS113 (Discrete Structures) 8:30-9:30 MWF D413 | [Course](https://classroom.google.com/u/3/c/NjE5MTE0ODkzNTY0) |
| COMPUTER PROGRAMMING 9322B - CS112L - TF | [Course](https://classroom.google.com/u/3/c/NjE4NDA4MDg5Mjky) |
| SAMCIS- FIT HW-7866 1:30-3:30 THURSDAY BSCS_DR MENNA D302 1ST SEM AY 2023-2024 | [Course](https://classroom.google.com/u/3/c/NjE3OTY2MDk2NjM4) |
| COMPUTER PROGRAMMING 9322A - CS112 - WS | [Course](https://classroom.google.com/u/3/c/NjE4NDA3NjA5ODM5) |
| INTRODUCTION TO COMPUTING 9321A - CS111 - TF | [Course](https://classroom.google.com/u/3/c/NjE4NDA1MTY0NjU3) |
| 930-1030 TThS GMATH (SAMCIS-1-9310) MATHEMATICS IN THE MODERN WORLD | [Course](https://classroom.google.com/u/3/c/NjE4NTU3ODA5NTgx) |
| 9426 330-430 MWF | [Course](https://classroom.google.com/u/3/c/NTIzNDY4NDAwMTgz) |
| CFE 101_9427_SAMCIS CUISON - TThS 12:30-1:30 PM | [Course](https://classroom.google.com/u/3/c/NjE4MDI3NTAyMDY3) |
| CIS-1-9375-CS314 2:30-3:30 TThS | [Course](https://classroom.google.com/u/3/c/NzkxNjMyMTIwMjgw) |
| CIS-1-9374-CS313 2:30-3:30 MWF | [Course](https://classroom.google.com/u/3/c/NzkxODY2MTg1OTAz) |
| CFE 105A_9378_SAMCIS BROÑOLA (8:30-10:00 AM) D823 | [Course](https://classroom.google.com/u/3/c/Nzk4NjkyMzg3NDgw) |
| CIS-2025-2-9322-CS222/CS222L 09:30-10:30 MTh / 10:30-12:00 MTh (D322/D528) | [Course](https://classroom.google.com/u/3/c/NzQ0ODA1MzI2NTQw) |
| CIS-2-9321-CS221 9:30-10:30 / 10:30-12:00 TF | [Course](https://classroom.google.com/u/3/c/NzMzOTkzMzM1ODEy) |
| 2:30-3:30 PM MWF GCWORLD CC: 9325 RM: D506 | [Course](https://classroom.google.com/u/3/c/NzM0MzI4NzAzMDUy) |
| 7864_FIT AQ_1130 W INSTRUCTOR: JOHNNY H SORIANO JR | [Course](https://classroom.google.com/u/3/c/NzQ0NzcyMDUxMTY0) |
| CFE 104_9326_SAMCIS LINGBAWAN - MWF 1:30-2:30 PM | [Course](https://classroom.google.com/u/3/c/NzQ2MDQyOTc2MDg0) |
| SAMCIS-GRVA-9354 DALINGAY, M. 2:30-3:30 TThS (BSCS) | [Course](https://classroom.google.com/u/3/c/NzA1MTQ3NDQ1MjA1) |
| 7899 FIT OA 3:30-5:30 M | [Course](https://classroom.google.com/u/3/c/NzAzNTA5NTA3NjY3) |
| 7025_NSTP-CWTS 1_SAMCIS CADINGPAL_07:30-8:30 AM TThS | [Course](https://classroom.google.com/u/3/c/NzA0MjE5MzM4NjM1) |
| SAMCIS_GPCOM_9325 7:30-8:30 AM | [Course](https://classroom.google.com/u/3/c/NjQ3MjYyNTQyODYw) |
| 7860_FIT HW-930F INSTRUCTOR: JOHNNY H SORIANO JR | [Course](https://classroom.google.com/u/3/c/NTIzMzgxNjg4Nzc5) |

## 4. Assignment Inventory

The inventory below counts formal Classroom assignment and question cards. Repeated prompt details are consolidated in course notes so the report does not duplicate long teacher instructions. “Missing” is the Classroom status observed on the card or detail view; it is not a conclusion based only on a passed deadline.

### CS 331 Practicum (Pre-Deployment - Short Term 2026)

Classwork showed no assignment or question cards and the Stream showed no teacher posts in the inspected view. The page showed no work due soon. The enrolled course may be preparatory or inactive at this point; course status beyond these visible views is uncertain. [Course](https://classroom.google.com/u/3/c/ODQyMTA3MDc3NDE2)

### CS THESIS (CS 411)

| Assignment | Posted | Due | Status | Requirements / output | Source |
|---|---|---|---|---|---|
| AI Micro-Credential | Sep 14 | Sep 28, 11:59 PM | Turned in on time | Enroll in and earn a free, self-paced AI micro-credential; exact credential evidence/output not visible in the inspected card. | [Assignment](https://classroom.google.com/u/3/c/ODc0NjY2NDMyNTMw/a/ODg0ODYyOTg3MDE0/details) |
| September Monthly Progress Report | Oct 6 | Oct 8, 11:59 PM | Turned in | Upload the updated report as `.docx` and send a copy to the FRIP contact; the teacher says no signature is required. | [Assignment](https://classroom.google.com/u/3/c/ODc0NjY2NDMyNTMw/a/ODg5MzExODU3OTEw/details) |
| August Monthly Report | Sep 2 | Sep 7, 11:59 PM | Turned in late | Report on monthly progress and online/face-to-face FRIP consultations; upload updated `.docx` and send a copy to FRIP. | [Assignment](https://classroom.google.com/u/3/c/ODc0NjY2NDMyNTMw/a/ODcyNTkzMDQzNDk5/details) |

**Course materials and task discovery:** The Sep 24 [Communication Template](https://drive.google.com/file/d/12rhe93FYUkTfNf3eUlw7OhEO6YVMnAUK/view?usp=classroom_web&authuser=3) is a Word document for requesting academic interviews or research collaboration; its description says the highlighted sections may be adapted. The Aug 17 [Undergraduate Research Course Guideline](https://drive.google.com/file/d/16mp4mzL5SXiNd24jodzUnVIYGXCZuexb/view?usp=classroom_web&authuser=3) is a linked PDF. Stream posts also required research-enablement seminar attendance Sep 12, 15, 17, and 19, and announced that students should contact their assigned FRIP and use an updated group/FRIP list. Those dated events are past; any attendance or email action is not verified here.

### CFE 106A_9707_SAMCIS PONGOD

| Assignment | Due | Status | Verified requirement / output pattern | Source |
|---|---|---|---|---|
| Journal #1 | Aug 22, 11:59 PM | Completed | Individual journal card. Later journal instructions provide the verified recurring format; #1 prompt detail was not individually opened. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc1OTk2/details) |
| Journal #2 | Aug 29, 11:59 PM | Completed | Same scope note as Journal #1. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc1OTk4/details) |
| Journal #3 | Sep 5, 11:59 PM | Completed | Same scope note as Journal #1. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDAw/details) |
| Journal #4 | Sep 12, 11:59 PM | Completed | Same scope note as Journal #1. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDAy/details) |
| Journal #5 | Sep 19, 11:59 PM | Completed | Same scope note as Journal #1. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDA0/details) |
| Week 2: August 23 | Aug 24, 11:59 PM | Completed | Weekly religious-involvement report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDk3/details) |
| Week 3: August 30 | Sep 2, 11:59 PM | Completed | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDk5/details) |
| Week 4: September 6 | Sep 7, 11:59 PM | Missing | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDAx/details) |
| Week 5: September 13 | Sep 14, 11:59 PM | Missing | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDAz/details) |
| Personal Assessment 1 | Sep 23, 11:59 PM | Missing | Assignment card present; specific prompt not captured in the inspected summary. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDA1/details) |
| Journal #6 | Oct 3, 11:59 PM | Turned in late | Five-sentence-minimum personal reflection, first-person voice, handwritten on paper and submitted as a clear photo; the teacher prohibits AI-generated personal reflections. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDA5/details) |
| Week 6: September 27 | Sep 28, 11:59 PM | Completed | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDA3/details) |
| Week 7: October 4 | Oct 5, 11:59 PM | Missing | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDA4/details) |
| Journal #7 | Oct 10, 11:59 PM | Missing | Later journal format applies where repeated; see course note. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDEw/details) |
| Week 8: October 11 | Oct 12, 11:59 PM | Completed | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDEx/details) |
| Week 9: October 18 | Oct 19, 11:59 PM | Missing | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDEz/details) |
| Journal #8 | Oct 17, 11:59 PM | Missing | Same later-journal instructions; Oct 17 is earlier than Journal #7's due date in the visible course sequence. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDE0/details) |
| Journal #9 | Oct 24, 11:59 PM | Missing | Later journal format; Classroom displayed “Yesterday” on Oct 25. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDE1/details) |
| Week 10: October 25 | Oct 26, 11:59 PM | Assigned | Weekly report; common task format below. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDE2/details) |
| Journal #10 | Oct 30, 11:59 PM | Assigned | Later journal format; specific reflection theme is in the task title, but personal response content is not included here. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDE4/details) |

For the **weekly involvement tasks**, the inspected instructions ask the student to state whether an activity was attended. If not, explain and skip the remaining activity fields; if yes, provide type/date/time/place, a one-sentence reflection, and a photo. Submit as Word or PDF rather than a private comment. The instructions describe 5 points for information and 5 for the photo; an explanation when no activity occurred receives 6 points, while missing work receives 0. Late submission may close after the due date.

For the **journal tasks**, the later inspected prompts require a personal reflection of at least five sentences, first-person voice, handwriting in pen on paper, and a clear, well-lit photo. They say the personal insight must be the student's own and not AI-generated. Late work loses 2 points per day and work more than five days late is not accepted. These repeated directions were verified on later journal tasks; earlier prompt-specific requirements were not individually expanded.

### CS 413 - PROFESSIONAL PRACTICE AND CYBERETHICS

| Assignment | Posted | Due | Status | Requirements / output | Source |
|---|---|---|---|---|---|
| CS 413 - PRELIM EXAMINATION | Sep 23 | Sep 23, 10:00 AM | Missing | Exam; Sep 22 Stream announcement says coverage includes three modules, ethical standards, and decision-making frameworks. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjE3MjE4MTU2/a/ODg2NjgxNjA5OTY5/details) |
| Prelim Project Submission | Oct 5 | Oct 5 (time not shown) | Missing; closed | Upload the group's prelim case-study PowerPoint; only the group leader should upload. Assigned group/case for this student was not verified. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjE3MjE4MTU2/a/ODczNzY5NjU0Mzk1/details) |

The Sep 9 [PRELIM GROUP PROJECT guidelines PDF](https://drive.google.com/file/d/1KNrP4MfexCoItVrDjSVBA0pR-MFUe4u5/view?usp=classroom_web&authuser=3) requires a real cybersecurity case study, at least three ethical issues, at least two ethical frameworks, credible sources, arguments on multiple sides, a defended ethical judgment, and three lessons for IT professionals. It describes a slide deck, 10–15 minute presentation, and Q&A; the Sep 29 schedule announcement later describes a 20-minute group slot split into 8 minutes for the case, 8 for questions, and 4 for transition. Its rubric totals 100 points across case understanding, evidence, ethical issues, analysis, judgment, presentation, and participation/Q&A. It allows limited AI support for learning, organization, research, and practice, but requires verification, understanding, citation, and original explanation; it bars submitting unexamined AI analysis or using AI to answer live Q&A.

Another Classwork material, [Activity 3 - Frameworks for Making Ethical Decisions](https://classroom.google.com/u/3/c/ODcyMjE3MjE4MTU2/m/ODg1MDUxOTky/details), links a four-page overtime-expense case activity. The PDF says students apply a five-step ethical decision framework, distinguish known facts from assumptions, identify stakeholders and competing values, assess alternatives, and defend a reasoned decision. No due date or submission requirement was visible on the material card, so it is recorded as actionable instructional material rather than a confirmed formal assignment.

### CIS-1-9711-CSE 15

| Assignment | Posted / edit | Due | Status | Requirements / evidence | Source |
|---|---|---|---|---|---|
| PRELIM EXAMINATION | Oct 9 | No due date | Graded, 68/100 | Assignment detail confirms a graded record; To-do's “Not turned in” preview conflicted with the detail page. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODkwMTIxNzc2OTMw/details) |
| MIDTERM ACTIVITY 2 | Oct 16 | Oct 22 | Turned in | Assignment card status verified; specific response content not included. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODc0MDA0Njg1Mjg4/details) |
| MIDTERM ACTIVITY 1 | Sep 29 | Oct 13 | Missing | Forum/schedule-related activity; the Oct 24 Stream post later gives group schedule slots for Oct 30, Nov 3, and Nov 5. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODg3OTI5NDYyMjky/details) |
| PRELIM ACTIVITY 4 | Sep 4; edited Oct 7 | Sep 8 | Graded | Edited after publication; content/status summary only. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODc3NTUyNjE1NTQ1/details) |
| PRELIM ACTIVITY 3 | Aug 25; edited Oct 7 | Aug 29 | Turned in | Edited after publication; content/status summary only. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODU2MTE5Mzg5OTc4/details) |
| Prelim Activity 2 | Aug 18; edited Sep 23 | Aug 22 | Graded | Edited after publication; content/status summary only. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODc0OTI0MDg1NjU2/details) |
| Prelim Activity 1 | Aug 11; edited Sep 23 | Aug 14 | Graded | Edited after publication; content/status summary only. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODcyMjA4MTk1MTc1/details) |
| COURSE GUIDELINES | Not visible | Aug 11 | Turned in late | Course guideline acknowledgement/task card. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODcyMjEwNDc0NjY4/details) |
| 2026-2027 CIS Instructional Laboratory Utilization Agreement [1st Sem] | Not visible | Aug 11 | Turned in late | Agreement task card; form contents not reproduced. | [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODcyMjA2NzEwMTc3/details) |

### CIS-1-9709-CS412

| Assignment | Posted | Due | Status | Requirements / output | Source |
|---|---|---|---|---|---|
| Midterm Project | Oct 20 | Nov 3, 11:59 PM | Assigned | 60-point group technical report for 6–7 members: SLU security/data-risk assessment using experience-based examples; incident response plan before/during/after incidents; six incident-response phases; and AI's possible role in SLU's future cybersecurity posture. The linked three-page PDF includes a 50-point rubric (15 security assessment, 15 IRP, 10 implementation steps, 10 AI role) plus 20 points for a consolidated peer-evaluation PDF. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/a/ODc0MTIyNDIxMTY1/details) · [Project PDF](https://drive.google.com/file/d/1lfTaWuTZe9yrknbWxav6CJD6m0Xjas3C/view?usp=classroom_web&authuser=3) |
| Midterm Activity #1 | Oct 6 | Oct 6, 11:59 PM | Missing; not accepting work | Question task based on slides 1–23; work in pairs or groups of three, identify teammates, and answer in the response box using the provided content. | [Question](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/sa/ODczNzgwOTMyNzI5/details) |
| Prelim Exam | Sep 23 | No due date | Turned in | No more detailed requirements captured. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/a/ODg2NTI0MTkxNDkz/details) |
| Prelim Quiz | Sep 18 | No due date | Assigned | 50 points; attachment links to a Google Form titled “CS 412 Prelim Quiz.” The form was not opened or submitted. | [Assignment](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/a/ODg1ODMzNDEzNDYz/details) |
| Activity #1 | Aug 25 | Aug 25, 11:59 PM | Completed | Question asks for a real-life personal/family cybersecurity incident, how it occurred, mitigation, and lesson learned; the teacher invites further elaboration in face-to-face class. | [Question](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/sa/ODc1NjEyNTcyODQz/details) |

### CIS-1-9712-CSE 30 - Special Topics 1

| Assignment | Posted | Due | Status | Requirements / output | Source |
|---|---|---|---|---|---|
| Presentation to be used by the group in the Midterm Group Project Presentation activity | Oct 19 | Oct 24 | Missing | One member per group uploads the slides for the term-project progress presentation. | [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODc0MDg0NjI2MTYy/details) |
| 5 October 2026 | Edited Oct 5 | Oct 5 | Missing | Question asks for the team's probable NLP study title, groupmates, and current assigned work. | [Question](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/sa/ODg5MDIzMzg4NTc5/details) |
| Prelim Exam Score | Sep 29 | No due date | Graded, 52/75 | Teacher asked students to mark the requirement as turned in. | [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODczNTU4OTI2MDg4/details) |
| Submission Bin - Presentation File for the Prelim Paper Presentation Exercise | Sep 14 | Sep 19 | Turned in | One team member uploads the team's presentation as PDF; other members mark turned in and comment with the submitter and team. This student's record shows Turned in, no personal attachment, and a private comment indicating that another member uploaded the shared PDF. | [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODg0ODY5NzExMzI3/details) |
| 10 Sep 2026 Submission Bin: Asynchronous Activity | Sep 10 | Sep 14 | Turned in | Attached instructions; PDF required. Task is framed as a practical NLP activity. | [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODc4NDA4NTU4Njk4/details) |
| 4 September 2026 (Group Presentation Preparation Update) | Sep 4 | Sep 4 | Turned in | Question requests a 10-minute group presentation with one key concept/fact emphasized. | [Question](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/sa/ODc3NTAxMjAzMzM2/details) |
| 4 September 2026 (Prelim Project Making) | Sep 4 | Sep 4 | Turned in | Group-based collection and preprocessing of domain-specific material for an NLP study. | [Question](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/sa/ODc2OTY4ODI5ODc3/details) |
| 20 August 2026 - Exercise Submission Bin | Aug 20 | Aug 24 | Completed/graded | Short Python POS-tagging program on ten selected words; required PDF filename pattern `YourNamePOSTaggingIllustration.pdf`. | [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODc1MDcxNzExOTgx/details) |
| 17 August 2026 - Asynchronous Activity | Aug 17 | Aug 17 | Completed/graded | Short acronym-expansion question (NLP, POS, LLM, RAG, GPT). | [Question](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/sa/ODc0NjcxOTI5Nzcy/details) |

Materials include [Term Project Paper Requirement - Reminder](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/m/ODg5NjE1OTg4MjA5/details), a two-page PDF describing an NLP project to build online language resources, such as domain-specific lexicons or NLP tools for governance. It says the expected state is collected/preprocessed/annotated resources, with ongoing lexicon improvement, corpus annotation, additional preprocessing, and development/deployment of NLP applications. A teacher comment says a group that publishes or deploys an output will receive a perfect final group score and warns against predatory publishers. The Oct 19 Stream post announced group progress presentations starting Oct 22; a later order list was not found in the inspected view.

### Archived historical sample: CIS-3-9318-CS331 Short Term SY 2025-2026

The [archived Classwork page](https://classroom.google.com/u/3/w/ODY3MTMzNjIzNjk5/t/all) showed 17 formal cards and three materials. Dates below are card-level due dates. Requirements and individual submission statuses were not expanded for these 17 cards; the **Practicum Summary** detail alone was confirmed Turned in (Google Forms link, no Classroom file attachment).

| Card title | Due |
|---|---|
| Technical Report | Aug 7, 11:59 PM |
| EVALUATION FORM | Aug 7, 12:00 PM |
| WEEKLY REPORTS REPOSITORY AFTER 24 JULY | Aug 7, 11:59 PM |
| WEEKLY Reports (20 July - 24 July) | Jul 28, 12:00 PM |
| WEEKLY Reports (13 July - 17 July) | Jul 21, 12:00 PM |
| WEEKLY Reports (06 July - 10 July) | Jul 14, 12:00 PM |
| WEEKLY Reports (29 June - 03 July) | Jul 7, 12:00 PM |
| WEEKLY Reports (22 June - 26 June) | Jun 30, 12:00 PM |
| WEEKLY Reports (15 June - 19 June) | Jun 23, 12:00 PM |
| WEEKLY Reports (08 June - 12 June) | Jun 16, 12:00 PM |
| Monthly Journal: June | Jul 6, 12:00 PM |
| Practicum Summary | Jul 10, 12:00 PM |
| WORK SCHEDULE FORM | Jun 19, 11:59 PM |
| WEEKLY REPORT GUIDELINES | Jun 12, 12:00 PM |
| DTR GUIDELINES | Jun 12, 12:00 PM |
| OVERTIME, UNDERTIME, LEAVES, AND ABSENCES | Jun 12, 12:00 PM |
| VIOLATIONS, DEDUCTION MATRIX, and GRADING SYSTEM | Jun 12, 12:00 PM |

The three visible materials were **Pre-deployment Checklist** (posted Jun 6), **Internship Program Parental Consent and Undertaking** (posted Jun 5), and **Report Template and Guidelines** (edited Jun 15). Their contents were not opened in this sample.

## 5. Pending and Upcoming Work

### Confirmed assigned or upcoming

| Urgency as of Oct 25 | Course | Work | Due / status | Notes |
|---|---|---|---|---|
| 1 | CFE | Week 10: October 25 | Oct 26, 11:59 PM — Assigned | Weekly participation record with reflection/photo evidence or an explanation if no participation. |
| 2 | CFE | Journal #10 | Oct 30, 11:59 PM — Assigned | Personal handwritten reflection and photo; own insight required. |
| 2 | Special Topics | Individual Essay Requirement for Midterm Period (Stream-only) | Oct 30 — announced; Classroom status unknown | One-page essay about one NLP topic (morphology, POS tagging, or machine translation), its present-day importance, context, research gap, and contribution; PDF via Turnitin. The instructor comments that AI-generated essays receive zero. [Course Stream](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz) |
| 3 | CS412 | Midterm Project | Nov 3, 11:59 PM — Assigned | Six-to-seven-person technical report, with rubric and consolidated peer-evaluation PDF described above. |
| Undated | CS412 | Prelim Quiz | Due date not displayed — Assigned | 50 points; Google Forms link. Do not infer whether or when it will close. |

### Formal items already marked Missing

Classroom showed **14 Missing items**: CFE (Week 4, Week 5, Personal Assessment 1, Journal 7, Journal 8, Journal 9, Week 7, Week 9); CS413 (Prelim Examination, Prelim Project Submission); CSE15 (Midterm Activity 1); CS412 (Midterm Activity #1, closed/not accepting work); Special Topics (Oct 5 question, Oct 24 presentation file). Some are past deadlines and some show closed status. No item was changed or resubmitted.

## 6. Possible Future Tasks

### Explicit teacher announcements or course materials

- **CSE15 final project schedule:** The [Final Project Guidelines PDF](https://drive.google.com/file/d/10JDPpPkbNP93TKn6DaT6RelaGeBfQI23/view?usp=classroom_web&authuser=3), posted Oct 16, gives a timeline: submit at least three ranked proposals Nov 3–6; consultations and writing Nov 9–Dec 1; Introduction and Methods Nov 16; revised Results/Discussion/Conclusion Nov 23; finalize paper, models, and prototype Nov 24–Dec 1; final submission Dec 2; defenses Dec 3–10. Proposal approval is required before proceeding. These are explicit guide milestones, not yet individual assignment cards in the inspected Classwork list.
- **CSE15 near-term project topic search:** The Oct 22 Stream post asks fourth-year students to find final-project topics on Oct 23. Whether a topic was selected is not verifiable from Classroom.
- **Special Topics term project:** The course PDF describes ongoing development/deployment of an NLP language resource/application; the Oct 7 comment adds publication/deployment advice. No separate final paper deadline was visible in the inspected material.
- **Special Topics presentations:** The Oct 19 Stream post says group presentations begin Oct 22 and that the order would follow. A follow-up order post was not found in the views inspected.

### Pattern-based prediction (not a confirmed assignment)

- **CFE weekly involvement task after Week 10 — low confidence.** A weekly assignment is present for Weeks 2–10, but no Week 11 card or announcement was found. The sequence suggests another weekly task may be posted; it could also end at Week 10.

## 7. Completed Work and Submission Patterns

Observed facts:

- CFE Journal #6 is marked **Turned in late** and has a JPG attachment named `IMG_20261005_001034.jpg`; the task instructions ask for a clear photo of a handwritten reflection. The attachment's personal content is intentionally not reproduced.
- CFE Week 8 is marked **Turned in** with a one-page DOCX attachment named `Religious_Involvement_October_11_2026.docx`. No grade was visible in the inspected details.
- In the Special Topics prelim paper-presentation submission, the student's own Classroom record is marked **Turned in** with no attachment. A private comment records that another team member uploaded the shared PDF, consistent with the teacher's one-uploader instruction. Names and private comment text are omitted.
- The archived short-term CS331 practicum “Practicum Summary” is marked **Turned in**, links to a Google Form, and shows “No work attached” in Classroom. This demonstrates that a form response can count as a submission without a Classroom file attachment; the form itself was not opened.
- CSE15 PRELIM EXAMINATION shows **68/100** and status **Graded** on its detail page. The To-do preview's “Not turned in” text conflicts with this detail record; the detail page is the stronger status evidence.
- Special Topics Prelim Exam Score shows **52/75** and is graded. Other prior course tasks show Turned in, Completed, or Graded states, but several individual attachments and feedback panels were not inspected.

Reasonable interpretations, kept separate from fact:

- Submission records suggest a mix of image-based individual work, Word/PDF uploads, shared group files, private comments used to acknowledge a teammate's upload, and external forms. They do **not** reveal which software or process produced the work.
- The few opened student artifacts are insufficient to characterize the student's writing style, general formatting preferences, or quality patterns. Personal reflection content was not evaluated or quoted.
- File naming is not uniform: the observed CFE DOCX uses a descriptive activity/date name, while the POS-tagging exercise has a prescribed filename pattern. This supports treating filenames as task-specific rather than assuming one global convention.

## 8. Teacher and Course Instruction Patterns

- **CFE:** Repeated individual reflection/photo evidence; weekly activities require attendance/no-attendance branching, specific activity details, and a photo. Later journal instructions explicitly require first-person handwritten reflections and prohibit AI-generated personal responses. Late penalties and a five-day acceptance limit are specified.
- **Thesis:** Monthly progress reports require `.docx` and an additional FRIP handoff. Teacher materials include a reusable academic-interview/collaboration letter template and a separate research-course guideline. Stream announcements carry required seminar attendance and advisor-coordination instructions.
- **CS413:** Group case-study work is rubric-heavy and combines research, ethical frameworks, source evaluation, a presentation, and live Q&A. A later announcement revised the group slot timing relative to the guide's presentation and Q&A durations. AI assistance is allowed in limited support roles with verification and original understanding; live Q&A must be answered by the student.
- **CSE15:** The final project guide prescribes a multi-part research paper/model/prototype/video/peer-evaluation package, APA 7, specified paper formatting, appendices, source and AI declarations, and a staged schedule. It contains a timing conflict: one section specifies a 10-minute video plus a long Q&A, while another gives a 15-minute video duration. The Stream also changes meeting and quiz dates.
- **CS412:** A group report has a distinct formal rubric and an additional consolidated peer-evaluation PDF. Other tasks include response-box questions that require course material or personal experience.
- **Special Topics:** Small exercises can specify code plus a named PDF; group milestones use one uploader; asynchronous activities require PDFs; the one-page essay has an explicit no-AI-generated-essay rule. Group work progresses from choosing a topic and collecting/preprocessing language resources to presentations and deployment.
- **Boards and current Practicum:** No current assignment card was visible. Boards has a large set of older resource materials; current practicum appears to be a preparatory shell in the inspected view.

## 9. Task Discovery and Update Channels

**Observed channels:**

1. **Formal Classwork cards** are the main source for deadlines and status, but do not contain every instruction.
2. **Stream posts** add task requirements, group schedules, event attendance, exam coverage, cancellations, and future project milestones. Examples include the Special Topics essay; thesis seminars and FRIP coordination; CS413 case-study schedule; CSE15 quiz and meeting changes; and CS412 schedule updates.
3. **Class comments** can carry meaningful updates. In CSE15, a comment confirms a quiz date. In Special Topics, a comment adds publication/deployment guidance to a material post.
4. **Linked Drive materials** contain rubrics, formats, and detailed project requirements absent from the assignment title/card.
5. **External forms** may serve as task content or submission destinations. The CS412 Prelim Quiz links to Google Forms, and the archived Practicum Summary is a form-based task.
6. **Gmail:** Two scoped searches for recent Classroom mail returned no results. No notification-driven discovery path was verified; this does not prove notifications are disabled or absent in other labels/time ranges/accounts.

**Observed update patterns:** CSE15 Classwork cards show edits after publication (Sep/Oct edits on several prelim activities). Stream posts later change schedules and exam timing. The CS413 project guide and later presentation schedule differ on the group slot breakdown. The Special Topics announcement promised a presentation order follow-up, but none was found in the inspected posts. These examples show why an agent would need to compare both the current task detail and later Stream/comment updates.

## 10. Representative Assignment Case Studies

| Example | What an autonomous system would need to understand, investigate, prepare, verify, and deliver |
|---|---|
| **Straightforward coding exercise — Special Topics POS tagging** | Understand a short Python task over ten selected words, use the course's POS-tagging examples, create the requested program/output, and match the prescribed PDF filename. Classroom shows the item completed/graded. [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODc1MDcxNzExOTgx/details) |
| **Research and argument — CS413 cybersecurity case study** | Identify the assigned case (the student's group is unknown), research credible sources, distinguish facts from assumptions, analyze at least three ethical issues with multiple frameworks and competing positions, defend a judgment, prepare cited slides, and prepare every member for live Q&A. It must reconcile guide timing with the later schedule. [Guidelines PDF](https://drive.google.com/file/d/1KNrP4MfexCoItVrDjSVBA0pR-MFUe4u5/view?usp=classroom_web&authuser=3) |
| **Creative/personal evidence — CFE journal and weekly activity** | Respect the human-only personal reflection rule, produce handwriting rather than generated prose, photograph it legibly, and distinguish a “no activity” explanation from a participation report requiring details and a photo. The system must not fabricate participation. [Journal #6](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDA5/details) · [Week 10](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx/a/ODcyMTgzNzc2MDE2/details) |
| **Several deliverables and sources — CSE15 final project** | Track a research proposal, staged paper sections, dataset, code/GitLab link, model, working prototype, video, peer report, AI declaration, Turnitin evidence, and live defense. It must handle proposal approval and inconsistent video-duration instructions. [Guidelines PDF](https://drive.google.com/file/d/10JDPpPkbNP93TKn6DaT6RelaGeBfQI23/view?usp=classroom_web&authuser=3) |
| **Ambiguous/undated task — CS412 Prelim Quiz** | The assignment is marked Assigned and worth 50 points, but has no due date in Classroom and points to an external Google Form. A system should record the missing deadline rather than infer one; quiz content was not inspected. [Assignment](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/a/ODg1ODMzNDEzNDYz/details) |
| **Genuine human experience — CS412 Activity #1** | Respond to a prompt about the student's or family's actual cybersecurity experience, how it occurred, mitigation, and lessons. The response cannot be reliably invented from course materials; the assignment is marked complete. [Question](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3/sa/ODc1NjEyNTcyODQz/details) |
| **Group submission mechanics — Special Topics presentation exercise** | Determine who submits the shared PDF, then record that the student marked turned in with a private comment instead of uploading a duplicate. The submission record verifies the workflow but not the presentation's content. [Assignment](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz/a/ODg0ODY5NzExMzI3/details) |
| **Completed and graded with conflicting UI — CSE15 prelim exam** | Prefer the detailed assignment record showing Graded/68 out of 100 over the stale or conflicting To-do “Not turned in” preview, while preserving the discrepancy in audit notes. [Assignment](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1/a/ODkwMTIxNzc2OTMw/details) |

## 11. Implications for a Future Academic AI Agent

### Observations from this account

- “To-do” is not a complete source: the Missing category showed 14, but the initial page rendered only eight cards; per-course Classwork revealed the remainder.
- Assignment cards may be only a shell for requirements stored in a linked PDF, a form, a material post, or a later Stream announcement/comment.
- Group tasks can have asymmetric submission behavior: one member uploads a shared file while other members only acknowledge the upload in Classroom.
- External submission types include PDFs, DOCX files, photos, Google Forms, Turnitin, and live presentations/defenses.
- Status labels can conflict between To-do and a detailed assignment record. Some tasks have no due date, and some closed tasks explicitly stop accepting submissions.
- Human participation and personal experience are essential in several tasks: attendance, real-life incidents, group presentation/Q&A, and personal reflection. Course instructions also apply different AI rules by task.

### Design suggestions inferred from those observations

- Treat the course list, Classwork, Stream, comments, linked materials, and To-do as connected but distinct evidence sources; keep a source URL and last-seen date per requirement.
- Store task facts separately from interpretation: posted/due date, displayed status, source type, deliverable format, team submission rule, and unresolved conflicts.
- Check both formal assignment updates and newer Stream/comment updates for the same course. A change detector can then revisit the relevant course and task rather than treating To-do as exhaustive.
- Do not infer missing deadlines, student participation, submission authorship, group membership, or completed work from title patterns. Require user input for genuine personal experience and live participation.
- Keep task-specific AI and citation rules attached to each task; the account contains both prohibited AI-generated personal essays/reflections and limited AI support policies.
- Preserve a discrepancy flag when Classroom views disagree, and prefer direct assignment detail for status while recording the competing preview.

## 12. Uncertainties and Access Limitations

- All eight enrolled courses were checked at Classwork and Stream level, but not every linked file or every old material was opened. “No card visible” is not proof that no work exists elsewhere.
- The 47 archived course names were enumerated; only one recent archived practicum course was sampled for assignment cards. Historical assignments from the other 46 classes remain unreviewed. The 17 card titles and three materials in that sample were visible, but only the Practicum Summary submission was opened in detail.
- The Drive connector returned empty direct-child lists for course folders and 404 for Classroom-linked file IDs. Browser previews worked for selected attachments, but this limits a systematic scan of submissions and feedback.
- The Gmail search was scoped to recent Classroom-related terms and found nothing. Other sender aliases, labels, older mail, or another connected mailbox could contain notifications.
- Some task instructions were summarized from cards/announcements; exact prompt text was not individually captured for every completed card. For example, CFE Journal #1–5 and Personal Assessment 1 were not expanded to read full prompts.
- The student's assigned case/group in CS413 and team/role in group projects were not verified. Classroom roster inspection was out of scope.
- Attendance at seminar, BGI/personality testing, campus events, or live presentations cannot be inferred from posts or assignment status.
- The CS413 project guide and later schedule have different presentation time breakdowns. The CSE15 final-project guide contains an internal video-duration inconsistency. No clarification was sought.
- The account's Classroom timezone was not explicitly displayed; due times are transcribed as seen, with no independent timezone conversion.

## 13. Source Index

### Classroom course pages

- [CS 331 Practicum](https://classroom.google.com/u/3/c/ODQyMTA3MDc3NDE2)
- [CS THESIS](https://classroom.google.com/u/3/c/ODc0NjY2NDMyNTMw)
- [CFE 106A](https://classroom.google.com/u/3/c/ODcyMTgzNzc1OTYx)
- [CS 413](https://classroom.google.com/u/3/c/ODcyMjE3MjE4MTU2)
- [CSE 15](https://classroom.google.com/u/3/c/ODcyMjA3MjQ0NTE1)
- [CS412](https://classroom.google.com/u/3/c/ODcyMTAyMDgxMjA3)
- [CSE 30 Special Topics](https://classroom.google.com/u/3/c/ODcyMDM4NDkyODUz)
- [CS Boards](https://classroom.google.com/u/3/c/NTEzNDI3MzY1MTY5)
- [Archived classes page](https://classroom.google.com/u/3/h/archived)

### Selected supporting materials

- CS413: [Prelim group project guidelines PDF](https://drive.google.com/file/d/1KNrP4MfexCoItVrDjSVBA0pR-MFUe4u5/view?usp=classroom_web&authuser=3); [Module 3 overtime case activity PDF](https://drive.google.com/file/d/1MYoXBrodgUJi6wgvXHP1WGTEosE4MOa_/view?usp=classroom_web&authuser=3)
- CSE15: [Final Project Guidelines PDF](https://drive.google.com/file/d/10JDPpPkbNP93TKn6DaT6RelaGeBfQI23/view?usp=classroom_web&authuser=3)
- CS412: [Midterm Project PDF](https://drive.google.com/file/d/1lfTaWuTZe9yrknbWxav6CJD6m0Xjas3C/view?usp=classroom_web&authuser=3)
- Special Topics: [Term project paper requirement PDF](https://drive.google.com/file/d/1rttvSE0F6d_nNYd6X8EI6dZdH1NG7cHk/view?usp=classroom_web&authuser=3)
- Thesis: [Communication template DOCX](https://drive.google.com/file/d/12rhe93FYUkTfNf3eUlw7OhEO6YVMnAUK/view?usp=classroom_web&authuser=3); [Undergraduate Research Course Guideline PDF](https://drive.google.com/file/d/16mp4mzL5SXiNd24jodzUnVIYGXCZuexb/view?usp=classroom_web&authuser=3)
- Gmail search scope used: `from:(classroom-noreply@google.com) newer_than:90d` and `{classroom.google.com "Google Classroom"} newer_than:90d -in:spam -in:trash`; both returned no messages.

---

*This report records visible evidence from a read-only investigation on Oct 25, 2026. It is not a statement that any missing assignment was submitted, that any event was attended, or that a task's underlying work was personally authored in a particular way.*