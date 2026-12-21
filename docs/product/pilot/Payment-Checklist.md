# SignalTrial | Payment and reconciliation checklist

**Draft · No payment request, mandate or invoice.** Finance owner [name] · Independent checker [name] · Order [ID] · Currency INR · Approved channel [reference] · Review date [date].

## Before committing to a paid engagement

- [ ] Confirm supplier entity, signatory, tax and invoicing position, payout destination and authorized customer accounts-payable contact. Confirm procurement approval and relevant purchase order.
- [ ] Agree on fee, taxes, any withholding, invoice milestone, due date, dispute handling, cancellation terms, refund owner and support contact. Have a qualified adviser review local requirements and timing. Record the decision outside the app.
- [ ] Select a permitted channel. For a bank transfer, independently confirm beneficiary details through a known route. For hosted payments, verify account activation, authorized roles, access security, fees, settlement reports and refund capability. Keep credentials and payment data outside SignalTrial.
- [ ] Rehearse success, wrong amount, delayed credit, duplicate, failure and refund handling in a sandbox or internal simulation. Reconcile the example to a synthetic bank entry. Record environment and reviewer. Obtain separate live approval.

## Invoice handoff

- [ ] Check signed terms, milestone evidence and billing instructions against the approved order. Stop on a mismatch or missed legal deadline.
- [ ] Use the approved invoicing system. Check the applicable supplier and buyer details, document type, unique reference, date, service period and description, required identifiers, classifications, place of supply, currency, amounts, taxes or exemptions, total due, due date and approval. Obtain any required electronic references. This checklist is insufficient to issue a tax document.
- [ ] Independently check amount, destination, expiry, live environment and whether a request already exists. Use a single approved request with a unique invoice reference. Only an authorized person may send it through the agreed channel.

## Reconciliation register

Record actual identifiers only in the approved finance system. Map each to one stable internal alias for local checking.

| Evidence | Entry |
|---|---|
| Signed order, acceptance and invoice | [references and dates] |
| Contract amount, tax and invoice face | [INR] + [INR] = [INR] |
| Mode, channel, transaction, status and gross | [test or live, trace, source record, amount, timestamp] |
| Settlement and bank entry | [payout reference, credit date, amount, fees and adjustments] |
| Reconciliation | [matching invoice, gross less fees versus bank, residual, exception and resolution] |
| Bookkeeping | [entries, tax treatment, receivable balance, reviewer and independent sign-off] |
| Subsequent exception | [refund, reversal, chargeback or dispute reference, remaining balance and owner] |

- [ ] Match the actual live payment to one invoice using the official provider or bank record. Confirm settled funds against the bank statement. A checkout screen, screenshot, signature or paid link alone is insufficient.
- [ ] For one full INR receipt, compare gross with invoice face and gross less settlement fees with the actual credit. Use zero fees only if confirmed. Reconcile to the smallest currency unit. A fee deduction changes cash received and delivery cost, never the customer’s agreed fee.
- [ ] Hold partial, duplicate, disputed, reversed, batched or withheld payments for manual allocation. Preserve the original event, investigate unexplained differences and suspend any paid claim. Never force a match by changing the tax, fee or currency.
- [ ] For a refund or credit, confirm entitlement under the agreement, obtain approval and use the verified original channel. Link the credit, return and bank evidence, update the books, flag the checklist, and correct commercial reporting.
- [ ] Finance determines revenue recognition separately. Check the delivery cost log and margin before offering a repeat engagement.

## Optional implementation references

No provider is selected. For a Razorpay-based review, check the official [test and live modes](https://razorpay.com/docs/payments/dashboard/test-live-modes/), [payment link states](https://razorpay.com/docs/payments/payment-links/states/) and [settlement reconciliation](https://razorpay.com/docs/payments/settlements/reconciliation/) documentation. For India, ask an adviser to check the current applicable invoice rules starting with [CBIC](https://cbic-gst.gov.in/gst-invoice-rules.html).
