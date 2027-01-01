# Cloudial Package Index

Use this catalog only through the reuse skills. Package IDs and API links are
trusted release inputs; do not substitute a different version without approval.

## Cloudial Date Input

- ID: `cloudial-date-input`
- Version: `1.0.0`
- Type: managed Salesforce second-generation package
- Namespace: `CloudialPackage`
- Package ID: `0HoJ6000000005uKAA`
- Version ID: `04tJ6000000LwukIAC`
- Install URL:
  `https://login.salesforce.com/packaging/installPackage.apexp?p0=04tJ6000000LwukIAC`
- Repository: `https://github.com/SupportCloudial/Cloudial-Date-Input`
- API:
  `https://github.com/SupportCloudial/Cloudial-Date-Input/blob/main/docs/API.md`
- LWC tag: `<cloudialPackage-cloudial-date-input>`
- Org requirement: Lightning Web Security for cross-namespace LWC use

### Use when

A Salesforce LWC or Flow Screen needs a date-only input with canonical
`YYYY-MM-DD` output, typed and calendar entry, locale or fixed display formats,
optional inclusive bounds, validation, configurable messages, or LTR/RTL
support.

### Do not use for

- Time or datetime values.
- A two-date range selector.
- Direct placement on App, Home, or Record Pages.
- Cross-namespace LWC use under legacy Lightning Locker.

### Public usage

Important attributes: `value`, `min`, `max`, `display-format`, `locale`,
`label`, `name`, `placeholder`, `field-level-help`, `required`, `disabled`,
`read-only`, `variant`, `direction`, and validation-message overrides.

`change` emits `event.detail.value` as `YYYY-MM-DD`. Public methods are
`checkValidity()`, `reportValidity()`, `setCustomValidity()`, `validate()`, and
`focus()`.

```html
<cloudialPackage-cloudial-date-input
  label="Start date"
  value={startDate}
  min={minimumDate}
  max={maximumDate}
  display-format="DD/MM/YYYY"
  required
  onchange={handleStartDateChange}
></cloudialPackage-cloudial-date-input>
```

## Cloudial Picklist Path

- ID: `cloudial-picklist-path`
- Version: `1.3.0`
- Type: managed Salesforce second-generation package
- Namespace: `CloudialPackage`
- Package ID: `0HoJ6000000005zKAA`
- Version ID: `04tJ6000000Lx5AIAS`
- Install URL:
  `https://login.salesforce.com/packaging/installPackage.apexp?p0=04tJ6000000Lx5AIAS`
- Repository: `https://github.com/SupportCloudial/Cloudial-Picklist-Path`
- API:
  `https://github.com/SupportCloudial/Cloudial-Picklist-Path/blob/main/docs/API.md`
- LWC tag: `<cloudialPackage-cloudial-picklist-path>`
- Org requirement: Lightning Web Security for cross-namespace LWC use

### Use when

A Salesforce LWC, Flow Screen, or Lightning record/app page needs a reusable
chevron picklist path driven by describe or an explicit step list, with
`event` / `update` / `readOnly` interaction, optional celebration, and
org/page RTL inherit or CSS theming.

### Do not use for

- Dependent picklist auto-filtering by a controlling field (pass explicit
  `steps` instead).
- Cross-namespace LWC use under legacy Lightning Locker.
- Shipping picklist value translations in the package (use org Translation
  Workbench; the LWC displays describe labels as returned).

### Public usage

Important attributes: `steps`, `value`, `interaction`, `disabled`,
`object-api-name`, `field-api-name`, `record-type-id`, `record-id`,
`excluded-values`, `label-overrides`, `disabled-values`, `variant`, and
`celebration-value`. Leave `direction` empty to inherit org/page direction.

`pathstepclick` emits `event.detail` as `{ value, label }`. Public method:
`celebrate()`.

```html
<cloudialPackage-cloudial-picklist-path
  steps={steps}
  value={status}
  interaction="event"
  celebration-value="Activated"
  onpathstepclick={handlePathStepClick}
></cloudialPackage-cloudial-picklist-path>
```

## Cloudial Advanced Table

- ID: `cloudial-advanced-table`
- Version: `1.5.0`
- Type: managed Salesforce second-generation package
- Namespace: `CloudialPackage`
- Package ID: `0HoJ60000000064KAA`
- Version ID: `04tJ6000000Lx84IAC`
- Install URL:
  `https://login.salesforce.com/packaging/installPackage.apexp?p0=04tJ6000000Lx84IAC`
- Repository: `https://github.com/SupportCloudial/Cloudial-Advanced-Table`
- API:
  `https://github.com/SupportCloudial/Cloudial-Advanced-Table/blob/main/docs/API.md`
- LWC tag: `<cloudialPackage-cloudial-advanced-table>`
- Org requirement: Lightning Web Security for cross-namespace LWC use
- i18n: package chrome via Custom Labels + Translations; host strings stay `@api`
- Cell types include generic `booleanBadge` (host `trueLabel`/`falseLabel`); `vipBadge` deprecated alias
- Chrome layout: optional `chrome-action-placement` (`header`\|`chrome`\|`toolbar`) and `chrome-buttons-variant` (`default`\|`icon`); Filter joins Columns/Refresh as icon-only in `icon` mode; header/bulk actions support `iconOnly` + `iconName`

### Use when

A Salesforce LWC needs a generic, themeable data grid with richer cell types
than base `lightning-datatable` — combobox / pencil edit, score meter,
boolean badge, row action menu — plus optional CRM chrome (search, filters,
column picker, header and bulk actions, optional action placement and
icon-only Filter/Columns/Refresh, optional per-action `iconOnly`), client-side
sort, draft Save/Cancel, and validation hooks, without host-app hardwiring.

### Do not use for

- Host-specific related-list or Apex-backed product grids (wire those in the
  consumer; this package is the nested table shell).
- Direct App Builder placement as a standalone page component (nested LWC
  only).
- Cross-namespace LWC use under legacy Lightning Locker.

### Public usage

Important attributes: `column-defs`, `data`, `key-field`, `title`,
`header-actions` (optional `iconOnly` + `iconName`), `bulk-actions`,
`enable-search`, `search-placeholder`, `search-fields`, `enable-filter`,
`filter-defs`, `enable-column-picker`, `enable-refresh`,
`chrome-action-placement`, `chrome-buttons-variant`, `record-noun`, `theme`,
`draft-values`, `selected-rows`, `show-save-cancel`, `errors`.

Events: `sort`, `cellchange`, `combovaluechange`, `save`, `cancel`,
`headeraction`, `rowselection`, `rowaction`. Methods: `checkValidity()`,
`reportValidity()`, `getValidationErrors()`, `clearDrafts()`.

```html
<cloudialPackage-cloudial-advanced-table
  title="Contacts"
  record-noun="contacts"
  key-field="id"
  column-defs={columnDefs}
  data={rows}
  selected-rows={selectedRows}
  header-actions={headerActions}
  bulk-actions={bulkActions}
  enable-search
  enable-filter
  filter-defs={filterDefs}
  enable-column-picker
  enable-refresh
  chrome-action-placement="chrome"
  chrome-buttons-variant="icon"
  theme="soft"
  onheaderaction={handleHeaderAction}
  onrowselection={handleRowSelection}
  onrowaction={handleRowAction}
  onsave={handleSave}
></cloudialPackage-cloudial-advanced-table>
```
