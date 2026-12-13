# AWS naming and tagging

AWS has no single mandatory resource naming scheme. Use a consistent pattern
and tags. Sources:

- [Tagging best practices](https://docs.aws.amazon.com/whitepapers/latest/tagging-best-practices/tagging-best-practices.html)
- [Tag naming and strategy](https://docs.aws.amazon.com/tag-editor/latest/userguide/best-practices-and-strats.html)
- [S3 bucket naming rules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html)

## Resource name pattern

```text
<org>-<workload>-<environment>-<region>-<resource-type>[-<suffix>]
```

Example: `acme-orders-prod-use1-queue`.

Use the EC2 `Name` tag for a human-readable name and keep IDs out of names.

## Tag key rules

- Use one case style everywhere.
- Prefer lowercase words separated by hyphens.
- Prefix organization keys with a namespace such as `acme:` to avoid clashes.
- Never use the reserved `aws:` prefix.
- Define an allowed tag dictionary and enforce it with tag policies.

## Recommended tags

| Key | Purpose | Example |
| --- | --- | --- |
| `acme:owner` | Responsible team | `platform-team` |
| `acme:environment` | Lifecycle stage | `prod` |
| `acme:project-id` | Cost allocation | `orders` |
| `acme:cost-center` | Finance mapping | `cc-1234` |
| `acme:data-classification` | Security handling | `internal` |

## Service-specific rules

| Resource | Rules |
| --- | --- |
| S3 bucket | Global; 3-63 chars; lowercase letters, digits, hyphens, dots; start and end with alphanumeric |
| IAM role/policy | Descriptive and path-friendly |
| Lambda | `<workload>-<environment>-<function>` |
| CloudFormation/CDK stack | `<workload>-<environment>-<component>-stack` |

Confirm service-specific limits in current AWS documentation.

## Examples

| Resource | Name |
| --- | --- |
| S3 bucket | `acme-orders-prod-use1-logs` |
| Lambda function | `orders-prod-create-order` |
| IAM role | `acme-orders-prod-lambda-exec-role` |
| Tag key | `acme:cost-center` |
