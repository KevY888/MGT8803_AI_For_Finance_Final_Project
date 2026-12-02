# 参考答案人工核对表

这些参考答案根据合同原文整理，**还没有经过人工核对**。请逐条对照下面的原文片段判断。

- **有值的格子**：看加粗的引文是否支持这个数值，以及这个数值是否符合字段定义（定义见下方“字段约定”）。
- **应为空（null）的格子**：看全文搜索的命中结果，确认合同里确实没有这一类维持性 covenant。命中的可能是定义、incurrence 测试或定价表，那些不算。
- 有疑问时点开 EDGAR 链接查原文。全部核对完后，在文末填写核对人和日期。

## 字段约定

- `max_leverage_ratio`：Maintenance covenant only (not incurrence tests or pricing grids). If the maximum varies by fiscal quarter, the lowest base level; temporary acquisition step-ups are ignored.
- `min_coverage_ratio`：Any maintenance interest, EBITDA-to-interest, or fixed-charge coverage covenant. If the minimum steps up over time, the level for the latest period stated.
- `min_liquidity_usd`：Minimum liquidity maintenance covenant, in whole dollars.
- `springing_trigger_usd`：For a springing covenant, the dollar floor of the availability threshold that activates it.
- `maturity_date`：Facility maturity or termination date, only if stated as a calendar date.

---

## 第一部分：6 份合同 × 5 个字段（跨合同抽取评估）

### Hasbro, Inc.（HAS_2026，Revolving credit agreement）

EDGAR：<https://www.sec.gov/Archives/edgar/data/46080/000095015726000171/ex10-1.htm>

**合同中所有“permit … Ratio / Liquidity”条款（共 3 处）。** 这份清单由关键词规则生成，也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。

> al Covenants. (a) Consolidated Interest Coverage Ratio . The Borrower shall not permit the Consolidated Interest Coverage Ratio as of the end of any fiscal quarter of the Borrower to be less than 3.00:1.00.

> n 3.00:1.00. (b) Consolidated Net Total Leverage Ratio . The Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable column opposite such fiscal quarter in the table below: Fiscal Quarters ended on or about Consolidated Net Total Leverage Ratio March 31, June 30 and December 31 of each fiscal year 3.75 to 1.00 September 30 of each fiscal year 4.00 to 1.00 provided that, in each case, (i) such ratio shall be calculated on a Pro Forma Basis for any Measurement Period including the fiscal quarter in which an acquisition or disposition occurs for which, in the case of an acquisition, the purchase price exceeds $100,000,000 or, in the case of a dispositi

> been consummated, then, notwithstanding the table above, the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed 4.25 to 1.00 for the fiscal quarter during which such acquisition was consummated and the four consecutive fiscal quarters immediately thereafter; and (iii) following the five consecutive fiscal quarter period set forth in clause (ii) , the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable table above for not fewer than four fiscal quarters before a subsequent Leverage Notice is delivered to the Administrative Agent.

#### 1. `max_leverage_ratio` = 3.75
- 原文页码：94；引文出现次数：1
> … Consolidated Net Total Leverage Ratio . The Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable column opposite such fiscal quarter in the table below: Fiscal Quarters ended on or about Consolidated Net Total Leverage Ratio **March 31, June 30 and December 31 of each fiscal year 3.75 to 1.00** September 30 of each fiscal year 4.00 to 1.00 provided that, in each case, (i) such ratio shall be calculated on a Pro Forma Basis for any Measurement Period including the fiscal quarter in which an acquisition or disposition occurs for which, in the case of an acquisition, the purchase price excee…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 2. `min_coverage_ratio` = 3.00
- 原文页码：94；引文出现次数：1
> … the Borrower or any Significant Subsidiary may acquire Capital Stock of any Subsidiary of the Borrower existing on the Effective Date from any then existing minority holder thereof. 7.04. [Intentionally Omitted]. 93 7.05. Financial Covenants. (a) Consolidated Interest Coverage Ratio . The Borrower **shall not permit the Consolidated Interest Coverage Ratio as of the end of any fiscal quarter of the Borrower to be less than 3.00:1.00**. (b) Consolidated Net Total Leverage Ratio . The Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable column opposite such fiscal quarter in the table below: Fiscal Quarters ended on or about Consolidated Net Total Leverage R…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 3. `min_liquidity_usd` = null（应为空）
- 全文搜索 `Liquidity[^.;]{0,200}?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 4. `springing_trigger_usd` = null（应为空）
- 全文搜索 `Availability\s+(?:is\s+)?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 5. `maturity_date` = 2031-02-20
- 原文页码：21；引文出现次数：1
> …the case may be) under the Loan Documents; or (c) any material impairment of (i) the validity, binding effect or enforceability of this Agreement or any of the other Loan Documents or (ii) the rights, remedies or benefits available to the Administrative Agent or any Lender under the Loan Documents. **“ Maturity Date ” means February 20, 2031** or, if maturity is extended pursuant to Section 2.20 , such extended maturity date as determined thereunder; provided , however , that, in each case, if such date is not a Business Day, the Maturity Date shall be the immediately preceding Business Day. “ Measurement Period ” means, at any date of d…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

### Church & Dwight Co., Inc.（CHD_2025，Revolving credit agreement）

EDGAR：<https://www.sec.gov/Archives/edgar/data/313927/000119312525161241/d931548dex101.htm>

**合同中所有“permit … Ratio / Liquidity”条款（共 1 处）。** 这份清单由关键词规则生成，也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。

> ts Subsidiaries on the Closing Date. 89 7.07 Reserved. 7.08 Financial Covenant. Permit the Interest Coverage Ratio as of the last day of any fiscal quarter, for the Measurement Period then ended, to be less than 3.75 to 1.00.

#### 6. `max_leverage_ratio` = null（应为空）
- 全文搜索 `Leverage Ratio[^.;]{0,200}?(?:exceed|in excess of|greater than)`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 7. `min_coverage_ratio` = 3.75
- 原文页码：90；引文出现次数：1
> …ny consumer product (whether or not similar to any product sold by the Borrower or any of its Subsidiaries) shall not be considered to be substantially different from the lines of business conducted by the Borrower and its Subsidiaries on the Closing Date. 89 7.07 Reserved. 7.08 Financial Covenant. **Permit the Interest Coverage Ratio as of the last day of any fiscal quarter, for the Measurement Period then ended, to be less than 3.75 to 1.00**. 7.09 Sanctions. Directly or indirectly, use the proceeds of any Credit Extension, or lend, contribute or otherwise make available such proceeds to any Subsidiary, joint venture partner or other individual or entity, to fund any activities of or business with any individual or entity, or in any Des…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 8. `min_liquidity_usd` = null（应为空）
- 全文搜索 `Liquidity[^.;]{0,200}?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 9. `springing_trigger_usd` = null（应为空）
- 全文搜索 `Availability\s+(?:is\s+)?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 10. `maturity_date` = 2030-07-17
- 原文页码：23；引文出现次数：1
> …d remedies of the Lead Administrative Agent or any Lender under any Loan Document (in the case of any Lender, other than as a result of an action or omission by such Lender); or (d) a material adverse effect upon the validity, binding effect or enforceability against the Borrower of this Agreement. **“ Maturity Date ” means July 17, 2030**; provided that if maturity is extended pursuant to Section 2.15 , the “Maturity Date” shall mean such maturity date as determined pursuant to such Section; provided , however , that, in each case, if such date is not a Business Day, the Maturity Date shall be the immediately preceding Business Day.…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

### McCormick & Company（MKC_2026，Term loan agreement）

EDGAR：<https://www.sec.gov/Archives/edgar/data/63754/000199937126009633/ex2-1.htm>

**合同中所有“permit … Ratio / Liquidity”条款（共 1 处）。** 这份清单由关键词规则生成，也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。

> ) 58 7.05 Consolidated EBITDA to Interest Expense Ratio . The Borrower will not permit the ratio of Consolidated EBITDA to Interest Expense to be less than 3.75:1.00 on the last day of each Fiscal Quarter, commencing with the last day of the first Fiscal Quarter ended after the Closing Date.

#### 11. `max_leverage_ratio` = null（应为空）
- 全文搜索 `Leverage Ratio[^.;]{0,200}?(?:exceed|in excess of|greater than)`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 12. `min_coverage_ratio` = 3.75
- 原文页码：7；引文出现次数：1
> … of the assets of the Borrower and its Subsidiaries, taken as a whole; provided that the Borrower and its Subsidiaries may dispose of assets or Equity Interests to a wholly owned Subsidiary or the Borrower. McCormick Term Loan Agreement (2026) 58 7.05 Consolidated EBITDA to Interest Expense Ratio . **The Borrower will not permit the ratio of Consolidated EBITDA to Interest Expense to be less than 3.75:1.00 on the last day of each Fiscal Quarter**, commencing with the last day of the first Fiscal Quarter ended after the Closing Date. 7.06 [Reserved] . 7.07 Sanctions . The Borrower will not, directly or indirectly, use the proceeds of any Loan, or lend, contribute or otherwise make available such proceeds to any Subsidiary, joint venture part…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 13. `min_liquidity_usd` = null（应为空）
- 全文搜索 `Liquidity[^.;]{0,200}?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 14. `springing_trigger_usd` = null（应为空）
- 全文搜索 `Availability\s+(?:is\s+)?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 15. `maturity_date` = null（应为空）
- 说明：Defined as three years after the Closing Date, which depends on conditions precedent; no calendar date is stated.
- 全文搜索 `“\s*(?:Maturity|Termination) Date\s*”\s*(?:means|has)`：命中 1 处
> …ss of the Borrower and its Subsidiaries taken as a whole or (b) the Borrower’s ability to perform and comply with its monetary obligations under this Agreement, any Note and each other Loan Document. **“ Maturity Date ” means** the date that is three years after the Closing Date (and, if such date is not a Business Day, the Maturity Date shall be the immediately preceding Business Day). “ Maximum Rate ” has the meaning spec…


- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

### Advance Auto Parts, Inc.（AAP_2025，Credit agreement amendment (conformed)）

EDGAR：<https://www.sec.gov/Archives/edgar/data/1158449/000119312525163851/d872318dex101.htm>

**合同中所有“permit … Ratio / Liquidity”条款（共 3 处）。** 这份清单由关键词规则生成，也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。

>  course of business. 80 SECTION 6.07. Minimum Liquidity . The Borrower will not permit Liquidity, tested as of the last day of each 28-day fiscal period (or, if applicable, 35-day fiscal period) (beginning with the fiscal period ending February 22, 2025), based on the daily average of the corresponding 28-day fiscal period (or, if applicable, 35-day fiscal period), to be less than $750,000,000.

> be less than $750,000,000. SECTION 6.08. Leverage Ratio . The Borrower will not permit the Leverage Ratio as of the last day of any period of four consecutive fiscal quarters to be in excess of 3.75 to 1.00.

> 3.75 to 1.00. SECTION 6.09. Consolidated Coverage Ratio . The Borrower will not permit the Consolidated Coverage Ratio to be less than (a) 1.50 to 1.00 for each period of four fiscal quarters ending on or before October 4, 2025 and (b) 1.75 to 1.00 for each period of four fiscal quarters ending on and after January 3, 2026.

#### 16. `max_leverage_ratio` = 3.75
- 原文页码：81；引文出现次数：1
> …ch 28-day fiscal period (or, if applicable, 35-day fiscal period) (beginning with the fiscal period ending February 22, 2025), based on the daily average of the corresponding 28-day fiscal period (or, if applicable, 35-day fiscal period), to be less than $750,000,000. SECTION 6.08. Leverage Ratio . **The Borrower will not permit the Leverage Ratio as of the last day of any period of four consecutive fiscal quarters to be in excess of 3.75 to 1.00**. SECTION 6.09. Consolidated Coverage Ratio . The Borrower will not permit the Consolidated Coverage Ratio to be less than (a) 1.50 to 1.00 for each period of four fiscal quarters ending on or before October 4, 2025 and (b) 1.75 to 1.00 for each period of four fiscal quarters ending on and after Jan…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 17. `min_coverage_ratio` = 1.75
- 原文页码：81；引文出现次数：1
> …f any period of four consecutive fiscal quarters to be in excess of 3.75 to 1.00. SECTION 6.09. Consolidated Coverage Ratio . The Borrower will not permit the Consolidated Coverage Ratio to be less than (a) 1.50 to 1.00 for each period of four fiscal quarters ending on or before October 4, 2025 and **(b) 1.75 to 1.00 for each period of four fiscal quarters ending on and after January 3, 2026**. SECTION 6.10. Dispositions . The Borrower will not make, and will not permit any Subsidiary to make, any Disposition or enter into any agreement to make any Disposition, except: (a) Dispositions of obsolete or worn out property, whether now owned or hereafter acquired, in the ordinary course of bu…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 18. `min_liquidity_usd` = 750000000
- 原文页码：81；引文出现次数：1
> …er will not permit Liquidity, tested as of the last day of each 28-day fiscal period (or, if applicable, 35-day fiscal period) (beginning with the fiscal period ending February 22, 2025), based on the daily average of the corresponding 28-day fiscal period (or, if applicable, 35-day fiscal period), **to be less than $750,000,000**. SECTION 6.08. Leverage Ratio . The Borrower will not permit the Leverage Ratio as of the last day of any period of four consecutive fiscal quarters to be in excess of 3.75 to 1.00. SECTION 6.09. Consolidated Coverage Ratio . The Borrower will not permit the Consolidated Coverage Ratio to be less t…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 19. `springing_trigger_usd` = null（应为空）
- 全文搜索 `Availability\s+(?:is\s+)?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 20. `maturity_date` = 2027-11-09
- 原文页码：24；引文出现次数：1
> …tion or with a fair market value, as applicable, of at least $25,000,000. “ Material Subsidiary ” means, as of any day, (a) any Domestic Subsidiary that is required to satisfy the Guarantee Requirement pursuant to Section 5.10 and (b) any Domestic Subsidiary that is not an Insignificant Subsidiary. **“ Maturity Date ” means November 9, 2027**; provided that, if (a) the Maturity Date would otherwise occur after the date that is ninety-one (91) days prior to any scheduled maturity date set forth in the Borrower Notes or any refinancing thereof (the “ Notes Maturity Date ”) and (b) any Borrower Notes are outstanding, then the Maturity Date…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

### Newell Brands Inc.（NWL_2026，ABL credit agreement）

EDGAR：<https://www.sec.gov/Archives/edgar/data/814453/000119312526328583/d157662dex101.htm>

**合同中所有“permit … Ratio / Liquidity”条款（共 1 处）。** 这份清单由关键词规则生成，也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。

> or after the Closing Date, a Financial Covenant Compliance Period is in effect, permit the Consolidated Fixed Charge Coverage Ratio to be less than 1.00 to 1.00 (determined as of the end of the fiscal quarter most recently ended for which financial statements have been (or were required to be) delivered pursuant to Section 6.1(a) or 6.1(b)) until such time as no Financial Covenant Compliance Period is in effect.

#### 21. `max_leverage_ratio` = null（应为空）
- 全文搜索 `Leverage Ratio[^.;]{0,200}?(?:exceed|in excess of|greater than)`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 22. `min_coverage_ratio` = 1.00
- 原文页码：6；引文出现次数：1
> …nt obligations as to which no claim has been asserted), the Borrowers shall not, and shall not permit any of its Subsidiaries to, directly or indirectly: 7.1 Consolidated Fixed Charge Coverage Ratio . If, at any time on or after the Closing Date, a Financial Covenant Compliance Period is in effect, **permit the Consolidated Fixed Charge Coverage Ratio to be less than 1.00 to 1.00** (determined as of the end of the fiscal quarter most recently ended for which financial statements have been (or were required to be) delivered pursuant to Section 6.1(a) or 6.1(b)) until such time as no Financial Covenant Compliance Period is in effect. 7.2 Indebtedness . Create, issue, incur, ass…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 23. `min_liquidity_usd` = null（应为空）
- 全文搜索 `Liquidity[^.;]{0,200}?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 24. `springing_trigger_usd` = 60000000
- 原文页码：6；引文出现次数：1
> …ve Agent and the Company and (ii) the Lenders and the Company. 39 “ Fee Payment Date ” means (a) 15 days following the last Business Day of each March, June, September and December and (b) the last day of the Revolving Commitment Period. “ Financial Covenant Compliance Period ” means any period (a) **beginning on any date on which Specified Availability is less than the greater of (x) 10% of the Line Cap and (y) $60 million** and ending on the subsequent date on which Specified Availability is greater than or equal to the greater of (x) 10% of the Line Cap and (y) $60 million for at least 20 consecutive days or (b) following the occurrence and during the continuance of an Event of Default. “ Financial Officer ” means, w…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 25. `maturity_date` = 2031-07-30
- 原文页码：6；引文出现次数：1
> …tribution to Consolidated EBITDA for the Applicable Reference Period exceeds 5.0% of Consolidated EBITDA for the Applicable Reference Period or (c) that is designated as a “Material Subsidiary” pursuant to the definition of Immaterial Subsidiary. “ Maturity Date ” means, as the context may require, **the earlier of (x) July 30, 2031, as such date may be extended in accordance with Section 2.26 (the “ Scheduled Maturity Date ”)** and (y) solely to the extent that any Material Indebtedness is outstanding as of the 91 st day prior to the then earliest scheduled maturity date of such Material Indebtedness and each day thereafter until and including the scheduled maturity date of such Material Indebtedness, the date that is 91 …

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

### Whirlpool Corporation（WHR_2026，ABL credit agreement）

EDGAR：<https://www.sec.gov/Archives/edgar/data/106640/000119312526272923/d144434dex101.htm>

**合同中所有“permit … Ratio / Liquidity”条款（共 1 处）。** 这份清单由关键词规则生成，也可能漏掉别的写法；如果不放心，可以在 EDGAR 原文里看 Negative Covenants 那一章。

> d set forth above for twenty (20) consecutive days after the Commencement Date, permit the Consolidated Fixed Charge Coverage Ratio for the most recently ended four quarter period (including, for the avoidance of doubt, the most recently ended four quarter period on the applicable Commencement Date) to be less than 1.00 to 1.00.

#### 26. `max_leverage_ratio` = null（应为空）
- 说明：Leverage ratios appear only as incurrence tests (e.g. 6.50 to 1.00 pro forma), not as a maintenance covenant.
- 全文搜索 `Leverage Ratio[^.;]{0,200}?(?:exceed|in excess of|greater than)`：命中 6 处
> …ither (x) such Indebtedness is in an amount not to exceed the Fixed Amount or (y) at the time of and immediately after giving effect to the assumption of such Indebtedness, the Consolidated Total Net **Leverage Ratio calculated on a pro forma basis does not exceed** 6.50 to 1.00, and (B) any Permitted Refinancing thereof; 139 (g) Indebtedness of Whirlpool or any Subsidiary as an account party in respect of trade letters of credit; (h) Indebtedness of Whirlpool o…

> …vided that such Swap Agreement complies with Section 7.16 ; (j) (A) Subordinated Indebtedness; provided that (i) after giving effect to the incurrence of such Indebtedness, the Consolidated Total Net **Leverage Ratio calculated on a pro forma basis does not exceed** 5.50 to 1.00, (ii) the aggregate principal amount of Indebtedness outstanding in reliance on this Section 7.11(j) in respect of which the primary obligor or a guarantor thereof is a Non-Loan Party sh…

> …itments thereunder are fully drawn (i) no Default shall have occurred and be continuing, (ii) (x) if such Indebtedness is in the form of Term Indebtedness Obligations, the Consolidated First Lien Net **Leverage Ratio calculated on a pro forma basis does not exceed** 2.50 to 1.00, (y) if such Indebtedness is not in the form of Term Indebtedness Obligations and is secured by Liens on the Collateral that rank junior in priority to the Liens securing the Secured Obl…

- （另有 3 处未显示）

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 27. `min_coverage_ratio` = 1.00
- 原文页码：142；引文出现次数：1
> …”) occurring on or after Effective Date on which Availability is less than the greater of (x) 10% of the Line Cap and (y) $135,000,000, and continuing until the date on which Availability shall have exceeded the threshold set forth above for twenty (20) consecutive days after the Commencement Date, **permit the Consolidated Fixed Charge Coverage Ratio for the most recently ended four quarter period (including, for the avoidance of doubt, the most recently ended four quarter period on the applicable Commencement Date) to be less than 1.00 to 1.00**. Section 7.14 Ownership of Borrowing Subsidiaries . Each Borrowing Subsidiary shall at all times be a wholly-owned Subsidiary of Whirlpool. Section 7.15 Investments, Loans, Advances, Guarantees and Acquisitions . Whirlpool will not, and will not permit any of its Subsidiaries to, purchase, hold or …

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 28. `min_liquidity_usd` = null（应为空）
- 全文搜索 `Liquidity[^.;]{0,200}?less than`：命中 0 处

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 29. `springing_trigger_usd` = 135000000
- 原文页码：44；引文出现次数：2
> …r’s participation obligation has been reallocated to other Lenders or Cash Collateralized in accordance with the terms hereof. “ Full Cash Dominion Period ” means (a) each period when a Default shall have occurred and be continuing and (b) each period beginning on the third consecutive Business Day **on which Availability is less than the greater of (x) 10% of the Line Cap and (y) $135,000,000**; provided that any such Full Cash Dominion Period commencing pursuant to clause (b) shall end when and if Availability shall have been not less than such specified level for twenty (20) consecutive days. “ GAAP ” means generally accepted accounting principles in the United States of America. “ Gove…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 30. `maturity_date` = null（应为空）
- 说明：Defined as the fifth anniversary of the Effective Date, which depends on conditions precedent; no calendar date is stated.
- 全文搜索 `“\s*(?:Maturity|Termination) Date\s*”\s*(?:means|has)`：命中 1 处
> …ator, so long as such first preceding Business Day is not more than five (5) Business Days prior to such Term SOFR Determination Day. “ Termination and Release Date ” is defined in Section 10.15(c) . **“ Termination Date ” means** the earlier of (a) the fifth anniversary of the Effective Date and (b) the date on which the Commitments terminate pursuant to the terms of this Credit Agreement. “ Total Revolving Extensions of Cred…


- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

---

## 第二部分：Hasbro 13 个字段（原有抽取评估）

EDGAR：<https://www.sec.gov/Archives/edgar/data/46080/000095015726000171/ex10-1.htm>

#### 31. `min_interest_coverage` = 3.00
- 字段含义：Minimum Consolidated Interest Coverage Ratio
- 原文页码：94；引文出现次数：1
> … the Borrower or any Significant Subsidiary may acquire Capital Stock of any Subsidiary of the Borrower existing on the Effective Date from any then existing minority holder thereof. 7.04. [Intentionally Omitted]. 93 7.05. Financial Covenants. (a) Consolidated Interest Coverage Ratio . The Borrower **shall not permit the Consolidated Interest Coverage Ratio as of the end of any fiscal quarter of the Borrower to be less than 3.00:1.00**. (b) Consolidated Net Total Leverage Ratio . The Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable column opposite such fiscal quarter in the table below: Fiscal Quarters ended on or about Consolidated Net Total Leverage R…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 32. `max_net_leverage_mar_jun_dec` = 3.75
- 字段含义：Maximum net leverage for quarters ended March, June and December
- 原文页码：94；引文出现次数：1
> … Consolidated Net Total Leverage Ratio . The Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable column opposite such fiscal quarter in the table below: Fiscal Quarters ended on or about Consolidated Net Total Leverage Ratio **March 31, June 30 and December 31 of each fiscal year 3.75 to 1.00** September 30 of each fiscal year 4.00 to 1.00 provided that, in each case, (i) such ratio shall be calculated on a Pro Forma Basis for any Measurement Period including the fiscal quarter in which an acquisition or disposition occurs for which, in the case of an acquisition, the purchase price excee…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 33. `max_net_leverage_sep` = 4.00
- 字段含义：Maximum net leverage for quarters ended September
- 原文页码：94；引文出现次数：1
> …mit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable column opposite such fiscal quarter in the table below: Fiscal Quarters ended on or about Consolidated Net Total Leverage Ratio March 31, June 30 and December 31 of each fiscal year 3.75 to 1.00 **September 30 of each fiscal year 4.00 to 1.00** provided that, in each case, (i) such ratio shall be calculated on a Pro Forma Basis for any Measurement Period including the fiscal quarter in which an acquisition or disposition occurs for which, in the case of an acquisition, the purchase price exceeds $100,000,000 or, in the case of a dispositi…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 34. `acquisition_step_up_ratio` = 4.25
- 字段含义：Temporary maximum net leverage after a qualifying acquisition
- 原文页码：94；引文出现次数：1
> … business disposed exceeds $100,000,000; (ii) upon written notice (such notice, a “ Leverage Notice ”) to the Administrative Agent from the Borrower that an acquisition with an aggregate consideration greater than or equal to $500,000,000 has been consummated, then, notwithstanding the table above, **the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed 4.25 to 1.00 for the fiscal quarter during which such acquisition was consummated** and the four consecutive fiscal quarters immediately thereafter; and (iii) following the five consecutive fiscal quarter period set forth in clause (ii) , the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable table above f…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 35. `acquisition_step_up_trigger_usd` = 500000000
- 字段含义：Minimum acquisition size that permits the leverage step-up
- 原文页码：94；引文出现次数：1
> …which, in the case of an acquisition, the purchase price exceeds $100,000,000 or, in the case of a disposition, the fair market value of assets or business disposed exceeds $100,000,000; (ii) upon written notice (such notice, a “ Leverage Notice ”) to the Administrative Agent from the Borrower that **an acquisition with an aggregate consideration greater than or equal to $500,000,000 has been consummated**, then, notwithstanding the table above, the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed 4.25 to 1.00 for the fiscal quarter during which such acquisition was consummated and the four consecutive fiscal quarters immediately thereafter; and (iii) following the five c…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 36. `step_up_duration_quarters` = 5
- 字段含义：Total fiscal quarters covered by the leverage step-up
- 原文页码：94；引文出现次数：1
> …has been consummated, then, notwithstanding the table above, the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed 4.25 to 1.00 for the fiscal quarter during which such acquisition was consummated and the four consecutive fiscal quarters immediately thereafter; and (iii) **following the five consecutive fiscal quarter period set forth in clause (ii)** , the Borrower shall not permit the Consolidated Net Total Leverage Ratio to exceed the applicable ratio set forth in the applicable table above for not fewer than four fiscal quarters before a subsequent Leverage Notice is delivered to the Administrative Agent. 7.06. Sanctions. The Loan Parties sh…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 37. `pro_forma_acquisition_threshold_usd` = 100000000
- 字段含义：Acquisition price above which leverage is tested pro forma
- 原文页码：94；引文出现次数：1
> …une 30 and December 31 of each fiscal year 3.75 to 1.00 September 30 of each fiscal year 4.00 to 1.00 provided that, in each case, (i) such ratio shall be calculated on a Pro Forma Basis for any Measurement Period including the fiscal quarter in which an acquisition or disposition occurs for which, **in the case of an acquisition, the purchase price exceeds $100,000,000** or, in the case of a disposition, the fair market value of assets or business disposed exceeds $100,000,000; (ii) upon written notice (such notice, a “ Leverage Notice ”) to the Administrative Agent from the Borrower that an acquisition with an aggregate consideration greater than or equal to $500,…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 38. `cash_netting_cap_usd` = 500000000
- 字段含义：Maximum unrestricted cash deducted from funded debt
- 原文页码：10；引文出现次数：1
> …credit outstanding and (v) any Recourse Obligations, plus (b) the aggregate amount of Indebtedness of the type referred to in clause (a) of another Person (other than the Borrower or a Subsidiary thereof) guaranteed by the Borrower or any of its Subsidiaries, plus (c) the Attributable Indebtedness, **minus (d) the lesser of (x) $500,000,000 and (y) the amount of unrestricted cash** then held by the Borrower and its Subsidiaries (as determined in accordance with GAAP); provided that there shall be excluded from Consolidated Net Total Funded Debt, without duplication, (x) Indebtedness incurred by the Borrower or its Subsidiaries under any offering of notes to the extent the pro…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 39. `cash_addback_cap_ltm_usd` = 250000000
- 字段含义：Cap on clause (v) cash add-backs in any four-quarter period
- 原文页码：9；引文出现次数：1
> …summated), including the amount of expenses related to retention awards and (v) unusual, non-recurring or onetime cash expenses, losses and charges (including restructuring, merger and integration charges) of the Borrower and its Subsidiaries; provided that, amounts added back under this clause (v) **shall not exceed $250 million in any four consecutive fiscal quarter period** and $400 million during the term of this Agreement (for the avoidance of doubt, commencing with the Effective Date of this Agreement) plus (c) [intentionally omitted] and minus (d) to the extent included in Consolidated Operating Profit (or Loss) for such period, unusual and non-recurring gains of …

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 40. `cash_addback_cap_term_usd` = 400000000
- 字段含义：Cap on clause (v) cash add-backs over the agreement term
- 原文页码：9；引文出现次数：1
> …unusual, non-recurring or onetime cash expenses, losses and charges (including restructuring, merger and integration charges) of the Borrower and its Subsidiaries; provided that, amounts added back under this clause (v) shall not exceed $250 million in any four consecutive fiscal quarter period and **$400 million during the term of this Agreement** (for the avoidance of doubt, commencing with the Effective Date of this Agreement) plus (c) [intentionally omitted] and minus (d) to the extent included in Consolidated Operating Profit (or Loss) for such period, unusual and non-recurring gains of the Borrower and its Subsidiaries for such period, …

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 41. `measurement_period_quarters` = 4
- 字段含义：Number of fiscal quarters in the Measurement Period
- 原文页码：21；引文出现次数：1
> …ty is extended pursuant to Section 2.20 , such extended maturity date as determined thereunder; provided , however , that, in each case, if such date is not a Business Day, the Maturity Date shall be the immediately preceding Business Day. “ Measurement Period ” means, at any date of determination, **the most recently completed four fiscal quarters of the Borrower** for which financial statements have been or are required to be delivered pursuant to Section 6.01(a) or 6.01(b) . “ Minimum Collateral Amount ” means, at any time, (i) with respect to Cash Collateral consisting of cash or deposit account balances provided to reduce or eliminate Fronting Exposure du…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 42. `ebitda_base` = Consolidated Operating Profit (or Loss)
- 字段含义：Starting measure in the Consolidated EBITDA definition
- 原文页码：9；引文出现次数：1
> …ny other Loan Document). “ Connection Income Taxes ” means Other Connection Taxes that are imposed on or measured by net income (however denominated) or that are franchise Taxes or branch profits Taxes. “ Consolidated EBITDA ” means, with respect to any particular fiscal period, the amount equal to **(a) Consolidated Operating Profit (or Loss) for such period**, plus (b) in each case without duplication, and to the extent deducted in calculating Consolidated Operating Profit (or Loss) for such period, (i) depreciation and amortization of the Borrower and its Subsidiaries, (ii) other non-cash charges of the Borrower and its Subsidiaries, (iii) unusual and …

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

#### 43. `maturity_date` = 2031-02-20
- 字段含义：Facility maturity date in YYYY-MM-DD format
- 原文页码：21；引文出现次数：1
> …the case may be) under the Loan Documents; or (c) any material impairment of (i) the validity, binding effect or enforceability of this Agreement or any of the other Loan Documents or (ii) the rights, remedies or benefits available to the Administrative Agent or any Lender under the Loan Documents. **“ Maturity Date ” means February 20, 2031** or, if maturity is extended pursuant to Section 2.20 , such extended maturity date as determined thereunder; provided , however , that, in each case, if such date is not a Business Day, the Maturity Date shall be the immediately preceding Business Day. “ Measurement Period ” means, at any date of d…

- [ ] 同意　　- [ ] 不同意，应为：＿＿＿＿＿＿　　备注：＿＿＿＿＿＿

---

共 43 条。核对人：＿＿＿＿＿＿　　日期：＿＿＿＿＿＿　　不同意的条数：＿＿＿＿
