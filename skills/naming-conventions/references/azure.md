# Azure naming

Based on Microsoft's Cloud Adoption Framework naming guidance. Verify limits
against the official documentation before relying on them:

- [Naming convention](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming)
- [Abbreviations](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations)
- [Naming rules and restrictions](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules)
- [Azure Naming Tool](https://github.com/mspnp/AzureNamingTool)

## Pattern

```text
<resource-type>-<workload>-<environment>-<region>-<instance>
```

Example: `pip-sharepoint-prod-westus-001`.

## Components

| Component | Examples |
| --- | --- |
| Resource type | `rg`, `vm`, `vnet` |
| Workload | `navigator`, `payments` |
| Environment | `prod`, `dev`, `qa`, `stage`, `test` |
| Region | `eastus2`, `westeu` |
| Instance | `001`, `002` |

## Common abbreviations

| Resource | Abbreviation |
| --- | --- |
| Resource group | `rg` |
| Virtual network | `vnet` |
| Subnet | `snet` |
| Network security group | `nsg` |
| Public IP | `pip` |
| Virtual machine | `vm` |
| Storage account | `st` |
| Key Vault | `kv` |
| App Service | `app` |
| Function app | `func` |
| SQL server | `sql` |
| SQL database | `sqldb` |
| Container registry | `cr` |
| AKS cluster | `aks` |
| Log Analytics workspace | `log` |
| Data Factory | `adf` |
| Management group | `mg` |
| Private endpoint | `pep` |

## Resources with special rules

| Resource | Scope | Length | Allowed | Note |
| --- | --- | --- | --- | --- |
| Storage account | Global | 3-24 | Lowercase letters and digits | No hyphens |
| Key Vault | Global | 3-24 | Letters, digits, hyphens | Must start with a letter |
| SQL server | Global | 1-63 | Lowercase letters, digits, hyphens | Cannot start or end with a hyphen |
| Resource group | Subscription | 1-90 | Letters, digits, `_ - . ( )` | Cannot end with a period |
| Container registry | Global | 5-50 | Letters and digits | No hyphens |
| Windows VM | Resource group | 15 for OS name | Letters, digits, hyphens | Azure resource name may be longer |

Rules differ by resource type and can change. Check the official rules for the
specific resource.

## Examples

| Resource | Name |
| --- | --- |
| Resource group | `rg-navigator-prod-eastus2-001` |
| Virtual network | `vnet-navigator-prod-eastus2-001` |
| Subnet | `snet-app-navigator-prod-eastus2-001` |
| Storage account | `stnavigatorprod001` |
| Key Vault | `kv-navigator-prod-001` |
| SQL database | `sqldb-navigator-prod-001` |
| Function app | `func-navigator-prod-eastus2-001` |

## Checklist

- Is the name unique in its scope?
- Is it within the length limit and character set?
- Does it avoid reserved words and trademarks for public endpoints?
- Does it match sibling resources?
- Do tags carry metadata instead of overloading the name?
