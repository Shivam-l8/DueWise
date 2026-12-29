# DAX measure reference

All measures below are embedded in model.bim. Use this to study how the portfolio report calculates its KPIs.

## Transactions

### Gross Spend
Purchase debits only, excluding transfers, repayments, income and refunds.

```dax
Gross Spend = DIVIDE(-CALCULATE(SUM(Transactions[Amount cents]), Transactions[Kind] = "Purchase"), 100)
```

### Purchase Count
```dax
Purchase Count = CALCULATE(COUNTROWS(Transactions), Transactions[Kind] = "Purchase")
```

### Transaction Count
```dax
Transaction Count = COUNTROWS(Transactions)
```

### Refunds
```dax
Refunds = DIVIDE(CALCULATE(SUM(Transactions[Amount cents]), Transactions[Kind] = "Refund"), 100)
```

### Recurring Spend
```dax
Recurring Spend = CALCULATE([Gross Spend], Transactions[Detected recurring] = "Yes")
```

### Recurring Spend Share
```dax
Recurring Spend Share = DIVIDE([Recurring Spend], [Gross Spend])
```

### Average Purchase
```dax
Average Purchase = DIVIDE([Gross Spend], [Purchase Count])
```

### Category Share
```dax
Category Share = DIVIDE([Gross Spend], CALCULATE([Gross Spend], REMOVEFILTERS(Category)))
```

### Latest Month Spend
```dax
Latest Month Spend = VAR LastDay = MAX('Calendar'[Date]) RETURN CALCULATE([Gross Spend], FILTER(ALL('Calendar'), 'Calendar'[Date] >= EOMONTH(LastDay,-1)+1 && 'Calendar'[Date] <= EOMONTH(LastDay,0)))
```

### Prior Month Spend
```dax
Prior Month Spend = VAR LastDay = MAX('Calendar'[Date]) RETURN CALCULATE([Gross Spend], FILTER(ALL('Calendar'), 'Calendar'[Date] >= EOMONTH(LastDay,-2)+1 && 'Calendar'[Date] <= EOMONTH(LastDay,-1)))
```

### Latest MoM Change
Latest visible calendar month versus prior calendar month, respecting the other filters.

```dax
Latest MoM Change = DIVIDE([Latest Month Spend]-[Prior Month Spend],[Prior Month Spend])
```

### Monthly Spend
```dax
Monthly Spend = [Gross Spend]
```

### Rolling 3M Avg
```dax
Rolling 3M Avg = VAR EndDate = MAX('Calendar'[Date]) VAR Window = FILTER(ALL('Calendar'), 'Calendar'[Date] >= EOMONTH(EndDate,-3)+1 && 'Calendar'[Date] <= EOMONTH(EndDate,0)) RETURN AVERAGEX(SUMMARIZE(Window, 'Calendar'[Month Sort]), VAR MonthKey = 'Calendar'[Month Sort] RETURN CALCULATE([Gross Spend], REMOVEFILTERS('Calendar'), 'Calendar'[Month Sort] = MonthKey))
```

### Signed Amount
```dax
Signed Amount = DIVIDE(SUM(Transactions[Amount cents]),100)
```

## Recurring

### Detected Patterns
```dax
Detected Patterns = COUNTROWS(Recurring)
```

### Candidate Monthly Estimate
Estimate from source detector; all four demo candidates are monthly.

```dax
Candidate Monthly Estimate = DIVIDE(SUM(Recurring[Estimated cents]),100)
```

### Candidates Pending Review
```dax
Candidates Pending Review = CALCULATE(COUNTROWS(Recurring),Recurring[Review status]="Review")
```

### Evidence Transactions
```dax
Evidence Transactions = SUM(Recurring[Evidence count])
```

### Estimated Cost
```dax
Estimated Cost = DIVIDE(SUM(Recurring[Estimated cents]),100)
```

### Min Observed Payment
```dax
Min Observed Payment = DIVIDE(MIN(Recurring[Min amount cents]),100)
```

### Max Observed Payment
```dax
Max Observed Payment = DIVIDE(MAX(Recurring[Max amount cents]),100)
```

### Typical Gap (days)
```dax
Typical Gap (days) = AVERAGEX(Recurring,DIVIDE(Recurring[Min gap days]+Recurring[Max gap days],2))
```

## Bills

### Confirmed Monthly Commitments
```dax
Confirmed Monthly Commitments = DIVIDE(SUM(Bills[Monthly cents]),100)
```

### Confirmed Bills
```dax
Confirmed Bills = COUNTROWS(Bills)
```

### Monthly Commitment
```dax
Monthly Commitment = DIVIDE(SUM(Bills[Monthly cents]),100)
```

## Plan Events

### Planned Amount
```dax
Planned Amount = DIVIDE(SUM('Plan Events'[Amount cents]),100)
```

### Opening Balance
```dax
Opening Balance = 640
```

### First Paycheque Delay
Disconnected what-if parameter; default 7 days.

```dax
First Paycheque Delay = SELECTEDVALUE('Delay Days'[Delay days], 7)
```

### Baseline Balance
```dax
Baseline Balance = VAR AsOf = MAX('Forecast Dates'[Date]) RETURN [Opening Balance]+DIVIDE(SUMX(FILTER(ALL('Plan Events'),'Plan Events'[Scheduled date]<=AsOf),'Plan Events'[Amount cents]),100)
```

### Scenario Balance
```dax
Scenario Balance = VAR AsOf = MAX('Forecast Dates'[Date]) VAR Delay = [First Paycheque Delay] RETURN [Opening Balance]+DIVIDE(SUMX(FILTER(ALL('Plan Events'),'Plan Events'[Scheduled date]+IF('Plan Events'[Delay eligible]="Yes",Delay,0)<=AsOf),'Plan Events'[Amount cents]),100)
```

### Zero Line
```dax
Zero Line = 0
```

### Scenario Minimum
```dax
Scenario Minimum = MIN([Opening Balance], MINX(ALL('Forecast Dates'), CALCULATE([Scenario Balance])))
```

### Baseline Minimum
```dax
Baseline Minimum = MIN([Opening Balance], MINX(ALL('Forecast Dates'), CALCULATE([Baseline Balance])))
```

### Scenario Ending Balance
```dax
Scenario Ending Balance = CALCULATE([Scenario Balance], FILTER(ALL('Forecast Dates'), 'Forecast Dates'[Date]=MAXX(ALL('Forecast Dates'),'Forecast Dates'[Date])))
```

### Baseline Ending Balance
```dax
Baseline Ending Balance = CALCULATE([Baseline Balance], FILTER(ALL('Forecast Dates'), 'Forecast Dates'[Date]=MAXX(ALL('Forecast Dates'),'Forecast Dates'[Date])))
```

### Days Below Zero
```dax
Days Below Zero = COALESCE(COUNTROWS(FILTER(ALL('Forecast Dates'),CALCULATE([Scenario Balance])<0)),0)
```

### Shortfall Amount
```dax
Shortfall Amount = MAX(0,-[Scenario Minimum])
```

### First Shortfall Date
```dax
First Shortfall Date = VAR FirstDate=MINX(FILTER(ALL('Forecast Dates'), CALCULATE([Scenario Balance])<0),'Forecast Dates'[Date]) RETURN IF(ISBLANK(FirstDate),"None",FORMAT(FirstDate,"mmm d"))
```

### Scenario Variance
```dax
Scenario Variance = [Scenario Balance]-[Baseline Balance]
```

### Additional Funds Needed
```dax
Additional Funds Needed = [Shortfall Amount]
```

## Dataset

### Evaluation Rows
```dax
Evaluation Rows = SUM(Dataset[Raw rows])
```

### Unique Evaluation Rows
```dax
Unique Evaluation Rows = SUM(Dataset[Unique rows])
```

### Duplicates in Test Data
```dax
Duplicates in Test Data = [Evaluation Rows]-[Unique Evaluation Rows]
```

### Labelled Recurring Series
```dax
Labelled Recurring Series = SUM(Dataset[Known series])
```

## Evaluation

### Correct Suggestions
```dax
Correct Suggestions = SUM(Evaluation[True positives])
```

### False Suggestions
```dax
False Suggestions = SUM(Evaluation[False positives])
```

### Missed Series
```dax
Missed Series = SUM(Evaluation[False negatives])
```

### Precision
```dax
Precision = DIVIDE([Correct Suggestions],[Correct Suggestions]+[False Suggestions])
```

### Recall
```dax
Recall = DIVIDE([Correct Suggestions],[Correct Suggestions]+[Missed Series])
```

### F1 Score
```dax
F1 Score = DIVIDE(2*[Precision]*[Recall],[Precision]+[Recall])
```

### DueWise Precision
```dax
DueWise Precision = CALCULATE([Precision],Evaluation[Method]="DueWise")
```

### DueWise Recall
```dax
DueWise Recall = CALCULATE([Recall],Evaluation[Method]="DueWise")
```

### Exact Match Recall
```dax
Exact Match Recall = CALCULATE([Recall],Evaluation[Method]="Exact match")
```

### Recall Lift (pp)
```dax
Recall Lift (pp) = 100*([DueWise Recall]-[Exact Match Recall])
```

### DueWise F1
```dax
DueWise F1 = CALCULATE([F1 Score],Evaluation[Method]="DueWise")
```

### DueWise False Suggestions
```dax
DueWise False Suggestions = CALCULATE([False Suggestions],Evaluation[Method]="DueWise")
```

### Automated Tests Passed
Reported capstone automated tests; not rerun here.

```dax
Automated Tests Passed = 15
```

## Quality Batch

### Import Rows

```dax
Import Rows = SUM('Quality Batch'[Raw Rows])
```

### Accepted Imports

```dax
Accepted Imports = SUM('Quality Batch'[Accepted Rows])
```

### Duplicate Candidates

```dax
Duplicate Candidates = SUM('Quality Batch'[Duplicate Candidate Rows])
```

### Rejected Imports

```dax
Rejected Imports = SUM('Quality Batch'[Rejected Rows])
```

### Import Acceptance Rate

```dax
Import Acceptance Rate = DIVIDE([Accepted Imports],[Import Rows])
```

### Duplicate Candidate Rate

```dax
Duplicate Candidate Rate = DIVIDE([Duplicate Candidates],[Import Rows])
```

### Import Rejection Rate

```dax
Import Rejection Rate = DIVIDE([Rejected Imports],[Import Rows])
```

### Quality Accepted Purchase Volume

```dax
Quality Accepted Purchase Volume = DIVIDE(SUM('Quality Batch'[Accepted Purchase Cents]),100)
```

### Import Batches

```dax
Import Batches = COUNTROWS('Quality Batch')
```

### Import Reconciliation Gap

```dax
Import Reconciliation Gap = [Import Rows]-[Accepted Imports]-[Duplicate Candidates]-[Rejected Imports]
```

### Previous Month Acceptance

```dax
Previous Month Acceptance = VAR Period = MAX('Quality Month'[Month Index]) VAR Prior = IF(MOD(Period,100)=1,Period-89,Period-1) RETURN CALCULATE([Import Acceptance Rate],FILTER(ALL('Quality Month'),'Quality Month'[Month Index]=Prior))
```

### Acceptance MoM (pp)

```dax
Acceptance MoM (pp) = VAR Previous = [Previous Month Acceptance] RETURN IF(NOT ISBLANK(Previous),100*([Import Acceptance Rate]-Previous))
```

## Quality Exceptions

### Exception Count

```dax
Exception Count = SUM('Quality Exceptions'[Exception Rows])
```
