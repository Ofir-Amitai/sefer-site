# Package index entry template

Fill every field from the release just created. Do not leave placeholders in the
file the skill writes.

```markdown
## <Display Name>

- ID: `<catalog-id>`
- Version: `<x.y.z>`
- Type: managed Salesforce second-generation package
- Namespace: `CloudialPackage`
- Package ID: `<0Ho…>`
- Version ID: `<04t…>`
- Install URL:
  `https://login.salesforce.com/packaging/installPackage.apexp?p0=<04t…>`
- Repository: `<https://github.com/…>`
- API:
  `<https://github.com/…/blob/main/docs/API.md>`
- LWC tag: `<cloudialPackage-kebab-name>`
- Org requirement: Lightning Web Security for cross-namespace LWC use

### Use when

<2–4 sentences: when reuse skills should pick this package.>

### Do not use for

- <explicit non-goals>

### Public usage

Important attributes: <list>.

Events / methods: <list>.

```html
<cloudialPackage-kebab-name
  …
></cloudialPackage-kebab-name>
```
```
