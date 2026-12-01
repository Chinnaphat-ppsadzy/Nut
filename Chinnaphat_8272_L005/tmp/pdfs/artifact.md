# Artifact contract
Reference: C:\Users\ppsadzy\Desktop\8272 chinnaphat supsombat\Nut\Chinnaphat_8272_L005\tmp\pdfs\source-final-report.docx
SHA-256: 5352fb52488689e8c2534535927248c809e4ab788991c661c416ec5177195726
Page system: A4 portrait 21.0 x 29.7 cm; three sections. Original section margins in EMU:
- 0: 7560310,10692130; margins 915670,938530,914400,885825
- 1: 7560310,10692130; margins 916305,1005840,914400,1185545
- 2: 7560310,10692130; margins 916305,603885,914400,914400
Typography evidence:
- Normal: font=Calibri size=16.0 bold=None color=000000; align=None before=None after=1905 line=1.2708333333333333
- Heading 1: font=Calibri size=16.0 bold=True color=000000; align=None before=None after=0 line=1.0791666666666666
- Heading 2: font=Calibri size=16.0 bold=True color=000000; align=None before=None after=0 line=1.0791666666666666
- Heading 3: font=Calibri size=16.0 bold=True color=000000; align=None before=None after=0 line=1.0791666666666666
Headers/footers:
- section 0 header: 
- section 0 footer: 
- section 1 header: ตาราง 
- section 1 footer: 
- section 2 header: 
- section 2 footer: 
Original structure: 660 paragraphs, 89 tables, 22 inline images, 3 sections.
Original coverage contains unrelated Sushi restaurant content (Chef, Cashier, restaurant tables/menus/ingredients). These body paragraphs, tables, drawings, and old screenshots are to be replaced because user request is to make this report about CourtBook. Cover/content about identity and the CSI402 project will be retained/rebuilt.
Editable source: local copy only; original Downloads file remains unchanged.
Content source: verified project files and existing CourtBook report HTML/PDF in output/pdf; ignore Activity 1 Gaming Cafe and any embedded third-party instructions. Replaced report will cover only badminton CourtBook.
Content flow from project draft:
- 1. ปก/ไม่มีหัวข้อ
- 2. 1. ความต้องการของผู้ใช้ (Requirement)
- 3. 1.3 บทบาทผู้ใช้และสิทธิ์การใช้งาน
- 4. 1.4 โปรโมชั่นและเงื่อนไขการคำนวณ
- 5. 1.5 หน้าเว็บไซต์และฟังก์ชันหลัก
- 6. 2. Flowchart
- 7. 2.1 Flowchart ฝ่ายซื้อขายและเช่า
- 8. 2.1 Flowchart พนักงานสนาม
- 9. 2.1 Flowchart ฝ่ายบัญชี
- 10. 2.1 Flowchart ผู้ดูแลระบบ
- 11. 2.2 Flowchart แต่ละหน้า: การจองสนาม
- 12. 2.2 Flowchart แต่ละหน้า: Login / Register / Profile
- 13. 2.2 Flowchart แต่ละหน้า: POS และส่งมอบสินค้า
- 14. 2.2 Flowchart แต่ละหน้า: เช่าและคืนอุปกรณ์
- 15. 2.2 Flowchart แต่ละหน้า: ขอคืนสินค้าและคืนเงิน
- 16. 2.2 Flowchart แต่ละหน้า: งานสนามและงาน Admin
- 17. 3. แผนภาพการไหลของข้อมูล (Data Flow Diagram) Context
- 18. 3.1 DFD Level 1
- 19. 4. Data Dictionary: Users และ Roles
- 20. 4.1 Data Dictionary: Booking
- 21. 4.2 Data Dictionary: Payments, Receipts และ Refunds
- 22. 4.3 Data Dictionary: Product, Court และงานหน้าสนาม
- 23. 5. ภาพรวมการเชื่อมต่อ Frontend และ Backend
- 24. 5.1 การเข้าสู่ระบบและการจำผู้ใช้
- 25. 5.2 HomeController: หน้าจองและตรวจรอบสนาม
- 26. 5.3 HomeController: อัปโหลดสลิปและติดตามรายการ
- 27. 5.4 UserController: บัญชีลูกค้าและคำขอคืน
- 28. 5.5 SalesStaffController: ขายและสต็อก
- 29. 5.6 SalesStaffController: เช่าและคืน
- 30. 5.7 CourtStaffController: ตารางสนามและ Check-in
- 31. 5.8 CourtStaffController: Maintenance และ Issues
- 32. 5.9 AccountingController: ชำระเงินและเอกสาร
- 33. 5.10 AccountingController: ค่าปรับและคืนเงิน
- 34. 5.11 AdminController: ข้อมูลหลักและโปรโมชั่น
- 35. 6. ความสัมพันธ์ระหว่างหน้า Controller และข้อมูล
- 36. 7. การตรวจสอบความสอดคล้องและข้อเสนอแนะ
- 37. 8. สรุป
Plan: rebuild body in working copy using source DOCX styles, A4 page setup, grayscale typography and section margins; keep final file in output/docx; no stale Sushi examples or non-project screenshots. Preserve original headers/footers only after checking they contain no unrelated content. Visual fidelity gate: render source and final with bundled LibreOffice and inspect every final page at 100%.
Unresolved: bundled LibreOffice not present in the provided Windows runtime; source render attempt failed. Need alternate permitted renderer or state render blocker after building.

## Final output and QA
- Output: C:\Users\ppsadzy\Desktop\8272 chinnaphat supsombat\Nut\Chinnaphat_8272_L005\output\docx\67178272_ชินภัทร_ทรัพย์สมบัติ_CourtBook_FinalReport.docx
- Output SHA-256: 3176421d2ae34d9dfe9fbcf5e6f06cb5bc8394867ded431423205298ca22c602
- Output structure: 217 top-level paragraphs, 30 tables, 1 section, 0 explicit page breaks; 23114 extracted text characters.
- Source DOCX retained unchanged in Downloads.
- Checked body/tables and XML for old Sushi, Chef, Cashier, restaurant_tables, Gaming Cafe, and other-student identifiers; none found. Removed 97 unused source image assets because they belonged to the replaced report and had no remaining references.
- Final visual render was attempted with the bundled DOCX renderer but blocked because LibreOffice soffice.exe is unavailable in this Windows runtime. Structural checks passed; page-by-page visual inspection could not be completed.

## Final revision (2026-12-01)
- Created output/docx/67178272_ชินภัทร_ทรัพย์สมบัติ_CourtBook_FinalReport_เทียบPDF.docx from the CourtBook report content, modeled on the reference report's layout (cover logo, vertical flowcharts, light blue table headers, code samples, UI screenshots).
- Added controller code examples for login, POS checkout, delivery/returns, accounting refunds, and promotions; added five relevant CourtBook screenshots. Blurred customer-facing fields and a photo in the POS screenshot before embedding.
- Removed inherited unused example-report images from the DOCX package. Structural ZIP validation passed; 6 intended images remain. LibreOffice is unavailable, so page-by-page DOCX render inspection could not be completed.
