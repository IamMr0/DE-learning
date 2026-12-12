# Study week 2 · Supporting lab 4 · Transactions, indexes, and database design

Use the worked example for the [Week 2 production exercise](../production-exercises.md#week-2). The independent build below is additional practice.

[Course lesson](../course/01-foundations.md#week-4-transactions-indexes-and-database-design) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w04.py) seeds the relational source and runs the [database probe](../../project/foundations.py). It observes an indexed customer lookup, attempts an invalid order-line write in a transaction, rejects a duplicate customer, and queries sales and order counts in the backup.

From the repository root, publish the report.

```text
python -m project.weeks --week 4 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/4) with [its API](http://localhost:3000/api/weeks/4). Next.js reads the same published `week-04.json` snapshot for both routes.

The foreign-key violation rolls back the simulated partial order. SQLite rejects the duplicate customer primary key. The backup restores four orders and 6,250 cents of completed sales. The lookup plan should reference `orders_customer_time` in the portable environment.

### Deployment check

Confirm the published report can still be read after the job's temporary database closes. Publish the same report from a clean environment and record the SQLite version with the observed plan. Use the course PostgreSQL two-session exercise for row-lock and visibility evidence.

## Independent project · Museum equipment loans

Give a museum registrar a screen for current equipment loans by gallery, with a reliable checkout command and a tested backup.

### Source fixture

Seed galleries G1 and G2 and equipment E1 and E2. Model `loans` and `loan_items` with foreign keys, and use an indexed active-loan lookup for equipment. Seed L1 for G1 with E1 checked out. Use synthetic gallery and equipment identifiers.

### Product to build

Persist the tables in PostgreSQL using the course Compose service. Write one checkout operation that creates a loan and allocates every item in a transaction. Enforce a database rule against two active loans for one item. Expose the current loans by gallery through a read-only API and screen. Use a separate script or command for checkout so deployment needs only a read-only web database credential.

### Acceptance and operations

Attempt L2 for G2 with E2 and an unknown item, then verify neither the loan nor E2's allocation remains. Attempt a new active allocation for E1 and confirm it is rejected. Retry L2 with E2 alone and verify one active loan per gallery. Restore a backup to a separate database, compare both API results, and document the write credentials, active lookup plan, and restore steps.

Spend 2 hours on constraints and transaction design, 5 hours on the checkout and view, and 2 hours on rollback and restore.
