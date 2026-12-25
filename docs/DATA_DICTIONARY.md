# Data Dictionary

## customers
| Column | Meaning |
|---|---|
| customer_id | Unique customer identifier |
| full_name | Synthetic customer name |
| email | Unique email-like identifier |
| city | Customer city |
| signup_date | Signup date (ISO YYYY-MM-DD) |
| acquisition_channel | Organic, Paid Search, Referral, Social, Partner |
| customer_status | active, inactive, suspended |

## merchants
Merchant identifier, merchant name, category, city and creation timestamp.

## transactions
| Column | Meaning |
|---|---|
| transaction_id | Unique payment attempt |
| customer_id / merchant_id | Foreign keys |
| transaction_ts | ISO timestamp |
| amount_paise | Positive integer amount in INR paise |
| currency | INR |
| payment_method | UPI, Card, Net Banking, Wallet |
| status | success, failed, pending, refunded |
| failure_reason | Populated only for failed attempts |
| device_type | Android, iOS, Web |

## subscriptions
Customer plan, monthly price in paise, start/end dates and lifecycle status.

## events
Product event timestamp, event name, session identifier and validated JSON properties.

## audit_log
Records transaction inserts and status changes through database triggers.

## Metric definitions
- Payment success rate = successful payment attempts / all payment attempts × 100.
- Successful payment value = sum of amount_paise where status is `success`.
- Refunds are reported separately; this demo does not assume a refund is a new successful payment.
- Churn is not inferred from a single failed payment. Subscription churn analysis should use explicit subscription status and effective dates.
