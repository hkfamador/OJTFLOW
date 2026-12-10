from datetime import date, datetime, time, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from app.models import (
    User,
    HostOrganization,
    StudentProfile,
    ShiftLog,
    DailyLog,
    MilestoneEvaluation,
)


class Command(BaseCommand):
    help = "Seeds OJTFlow with Instructor Lyca Juromay, 25 BSCS trainees, 8-hr weekday shifts, and street addresses."

    def handle(self, *args, **options):
        # 1. Clean up any legacy instructor or duplicate Lyca student accounts
        User.objects.filter(username="clarissa.reyes").delete()
        for u in User.objects.filter(full_name__icontains="Lyca") | User.objects.filter(username__icontains="lyca"):
            if u.username != "lyca.juromay":
                u.delete()

        # 2. Create / Update OJT Instructor: Lyca Juromay
        instructor, _ = User.objects.update_or_create(
            username="lyca.juromay",
            defaults={
                "full_name": "Lyca Juromay",
                "email": "lyca.juromay@usm.edu.ph",
                "role": User.Role.FACULTY,
                "is_staff": True,
            },
        )
        instructor.set_password("Password123!")
        instructor.save()
        StudentProfile.objects.filter(user=instructor).delete()

        # 3. Host Organizations with complete building & street addresses
        orgs_data = [
            (
                "USM Information & Communications Technology Office",
                "Higher Education & Enterprise IT",
                "2nd Floor, Administration Building, USM Avenue, Barangay Poblacion, Kabacan, 9407 North Cotabato",
                "Engr. Ramon D. Villanueva",
            ),
            (
                "Kidapawan Cloud & Web Solutions",
                "Software & Cloud Engineering",
                "Unit 304, Metro Kidapawan Tech Hub Building, Quezon Boulevard, Barangay Poblacion, Kidapawan City, 9400 Cotabato",
                "Ms. Katrina M. Dela Cruz",
            ),
            (
                "Cotabato Provincial ICT Division",
                "Public Sector Systems & Networking",
                "Ground Floor, Provincial Capitol Annex Building, Maharlika Highway, Barangay Amas, Kidapawan City, 9400 Cotabato",
                "Mr. Ferdinand S. Bautista",
            ),
            (
                "Kabacan Digital & Data Systems",
                "Data Analytics & Web Development",
                "2nd Floor, Alano Commercial Building, Rizal Avenue corner Bonifacio Street, Barangay Poblacion, Kabacan, 9407 North Cotabato",
                "Engr. Clarisse T. Mendoza",
            ),
            (
                "Mindanao AgriTech Analytics Corp.",
                "AgriTech & IoT Software Solutions",
                "Suite 201, Agribusiness Innovation Center, Davao–Cotabato National Highway, Barangay Kayaga, Kabacan, 9407 North Cotabato",
                "Mr. Jonathan P. Morales",
            ),
        ]

        orgs = []
        for name, industry, address, supervisor in orgs_data:
            org, _ = HostOrganization.objects.update_or_create(
                name=name,
                defaults={
                    "industry": industry,
                    "address": address,
                    "supervisor_name": supervisor,
                },
            )
            orgs.append(org)

        # 4. 25 Active BSCS Student Trainees (Hannah Famador + 24 cohort peers including Trisha Mae Alcantara)
        cohort = [
            ("hannah.famador", "Hannah Kaye S. Famador", "2023-00412", 312, 2),
            ("mark.santos", "Mark Anthony B. Santos", "2023-00413", 360, 1),
            ("angelica.reyes", "Angelica Mae C. Reyes", "2023-00414", 344, 1),
            ("joshua.ramos", "Joshua Emmanuel D. Ramos", "2023-00415", 296, 1),
            ("patricia.garcia", "Patricia Anne L. Garcia", "2023-00416", 384, 0),
            ("christian.mendoza", "Christian Jay R. Mendoza", "2023-00417", 144, 1),
            ("nicole.fernandez", "Nicole Claire S. Fernandez", "2023-00418", 352, 1),
            ("kevin.torres", "Kevin Patrick G. Torres", "2023-00419", 328, 0),
            ("camille.villanueva", "Camille Joy T. Villanueva", "2023-00420", 376, 1),
            ("daniel.bautista", "Daniel Vincent M. Bautista", "2023-00421", 112, 1),
            ("kyla.navarro", "Kyla Denise P. Navarro", "2023-00422", 336, 0),
            ("rafael.aquino", "Rafael Miguel A. Aquino", "2023-00423", 320, 1),
            ("jasmine.castillo", "Jasmine Kate E. Castillo", "2023-00424", 368, 0),
            ("aldrin.lim", "Aldrin Paolo V. Lim", "2023-00425", 256, 1),
            ("bianca.morales", "Bianca Sofia N. Morales", "2023-00426", 344, 1),
            ("jerome.cruz", "Jerome Benedict F. Cruz", "2023-00427", 312, 0),
            ("danica.salazar", "Danica Rose H. Salazar", "2023-00428", 352, 1),
            ("paolo.domingo", "Paolo Gabriel K. Domingo", "2023-00429", 128, 0),
            ("shaira.tolentino", "Shaira Mae O. Tolentino", "2023-00430", 360, 0),
            ("vincent.pascual", "Vincent Lloyd Q. Pascual", "2023-00431", 328, 1),
            ("alyssa.soriano", "Alyssa Nicole W. Soriano", "2023-00432", 384, 0),
            ("cedric.manalo", "Cedric James Y. Manalo", "2023-00433", 264, 1),
            ("clarissa.ocampo", "Clarissa Mae Z. Ocampo", "2023-00434", 336, 1),
            ("kenneth.vergara", "Kenneth Bryan R. Vergara", "2023-00435", 320, 0),
            ("trisha.alcantara", "Trisha Mae Alcantara", "2023-00436", 344, 1),
        ]

        standard_tasks = [
            "Developed REST API endpoints and tested MySQL database indexing.",
            "Configured campus workstation VLANs and documented network topology.",
            "Built responsive Bootstrap 5 dashboard modules and validated form inputs.",
            "Conducted automated QA regression testing and compiled weekly sprint notes.",
            "Assisted database migration scripts and verified daily backup integrity.",
            "Troubleshot local DNS routing and updated office server patch logs.",
            "Designed relational ER diagrams and normalized student record tables.",
            "Implemented CSRF token headers and verified form validation rules.",
        ]

        hannah_long_narratives = [
            "Completed end-to-end integration of the Chart.js analytics dashboard endpoints, verified JSON payload serialization for both approved and pending daily log series, and resolved cross-browser CSS layout alignment issues across desktop and mobile viewports during morning QA testing with the USM ICT engineering team.",
            "Conducted comprehensive MySQL 8 relational schema indexing and query optimization for the practicum reporting module, reducing DTR summary query latency by 42%, and documented backup verification procedures in the office operations handbook for supervisor sign-off.",
            "Designed and implemented role-based access control (RBAC) middleware validation checks, tested CSRF token headers across all asynchronous Fetch API POST/DELETE endpoints, and audited form input sanitization rules to prevent XSS injection.",
            "Configured departmental VLAN switch ports across the third-floor computer laboratories, mapped updated IP subnet allocations in the network topology diagram, and assisted senior network engineers with DNS failover diagnostics.",
        ]

        tz = timezone.get_current_timezone()

        for idx, (uname, full_name, stud_no, target_approved, pending_cnt) in enumerate(cohort):
            user, _ = User.objects.update_or_create(
                username=uname,
                defaults={
                    "full_name": full_name,
                    "email": f"{uname}@usm.edu.ph",
                    "role": User.Role.STUDENT,
                },
            )
            user.set_password("Password123!")
            user.save()

            org = orgs[idx % len(orgs)]
            profile, _ = StudentProfile.objects.update_or_create(
                user=user,
                defaults={
                    "student_number": stud_no,
                    "organization": org,
                    "advisor": instructor,
                    "target_hours": Decimal("486.00"),
                },
            )

            # Rebuild clean 8.00-hr weekday shifts
            profile.daily_logs.all().delete()
            profile.shift_logs.all().delete()

            approved_days = target_approved // 8
            curr = date(2026, 11, 27)
            created_days = 0
            while created_days < approved_days:
                if curr.weekday() < 5:
                    summary = standard_tasks[(created_days + idx) % len(standard_tasks)]
                    DailyLog.objects.create(
                        student=profile,
                        log_date=curr,
                        task_summary=summary,
                        hours_rendered=Decimal("8.00"),
                        status=DailyLog.Status.APPROVED,
                        advisor_remarks="Verified by instructor.",
                        reviewed_by=instructor,
                    )
                    if created_days < 5:
                        cin = timezone.make_aware(datetime.combine(curr, time(8, 0, 12)), tz)
                        cout = timezone.make_aware(datetime.combine(curr, time(17, 0, 18)), tz)
                        ShiftLog.objects.create(
                            student=profile,
                            clock_in=cin,
                            clock_out=cout,
                            computed_hours=Decimal("8.00"),
                        )
                    created_days += 1
                curr -= timedelta(days=1)

            for p in range(pending_cnt):
                p_date = date(2026, 12, 10) - timedelta(days=p)
                DailyLog.objects.create(
                    student=profile,
                    log_date=p_date,
                    task_summary=standard_tasks[(idx + p) % len(standard_tasks)],
                    hours_rendered=Decimal("8.00"),
                    status=DailyLog.Status.PENDING,
                )

            if uname == "hannah.famador":
                top_logs = list(profile.daily_logs.order_by("-log_date")[:4])
                for log_obj, narrative in zip(top_logs, hannah_long_narratives):
                    log_obj.task_summary = narrative
                    log_obj.save()

            MilestoneEvaluation.objects.update_or_create(
                student=profile,
                milestone_name="Midterm Technical Review",
                defaults={
                    "evaluator": instructor,
                    "score": Decimal("95.00") if target_approved >= 312 else Decimal("86.50"),
                    "feedback": "Consistent attendance, clean technical documentation, and strong system delivery.",
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded Instructor {instructor.full_name} ({instructor.username}) and {StudentProfile.objects.count()} trainees (8.00-hr weekday logs)."
            )
        )

