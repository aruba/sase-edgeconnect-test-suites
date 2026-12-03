# Standard Prompts for API and Test Generation

> **Note**: Copilot follows detailed guidelines from `.github/copilot-instructions-lean.md` and `.github/guides/` folder. Use the prompts below as quick reference templates.

---

## API Wrapper Generation

### Basic Prompt
```
[API] Generate <EdgeConnect/GMS> API module for <feature/tag_name>
```

**Examples:**
```
[API] Generate EdgeConnect API for BGP

[API] Generate GMS API for zones

[API] Generate EdgeConnect API using testbed tb-bangalore-01
```

**Note**: Copilot will automatically:
- Ask if you want EdgeConnect or GMS APIs
- Ask if you want to use existing spec or download from testbed
- Run the generator with proper parameters
- Follow all coding standards from instructions file

---

## Test Case Generation (3 Primary Use Cases)

### 1. Generate Tests from Test Plan Document

**Supported formats**: `.txt`, `.md` (attach file to chat)

```
[API] Generate automated test cases from attached test plan
```

**Example:**
```
[TEST] Generate test cases from attached OSPF_Test_Plan.txt
```

**Note**: Test plan should contain test scenarios with steps and expected results.

---

### 2. Generate Tests from Manual Steps

```
[TEST] Generate test case for <feature_name>
Test Steps:
1. <Step 1>
2. <Step 2>
3. <Step 3>
Expected Result: <Expected outcome>
```

**Example:**
```
[TEST] Generate test case for BGP neighbor configuration
Test Steps:
1. Configure BGP with AS number 65001
2. Add BGP neighbor <redacted-ip> with remote AS 65002
3. Verify neighbor reaches established state
4. Delete BGP configuration
Expected Result: BGP neighbor should reach established state within 30 seconds
```

---

### 3. Generate Tests from JIRA Ticket

**Requires**: Atlassian MCP server access

```
[TEST] Generate test cases from JIRA ticket <JIRA-ID>
```

**Examples:**
```
[TEST] Generate test cases from JIRA ticket VXOA-12345

[TEST] Generate regression tests from GMS-9876
```

**Note**: Copilot will fetch ticket details automatically and generate tests based on scenarios mentioned.

---

## Combined API + Test Generation

```
[API] [TEST] Create complete module for <feature_name>
```

**Example:**
```
[API] [TEST] Create complete VLAN module
```

---

## Quick Command Reference

### API Generation
```bash
# Just say:
[API] Generate EdgeConnect API for route_policy

# Copilot handles the rest (asks questions, runs generator)
```

### Test Generation from Document
```bash
# Attach test_plan.txt or test_plan.md to chat, then say:
[TEST] Generate tests from attached test plan
```

### Test Generation from Steps
```bash
[TEST] Generate test for interface configuration
Test Steps:
1. Configure interface with IP
2. Verify configuration
3. Test after reboot
4. Delete configuration
```

### Test Generation from JIRA
```bash
[TEST] Generate tests from GMS/VXOA-12345
```

---

## Common Patterns

### CRUD Tests
```
[TEST] Generate CRUD tests for <resource>
```

### Configuration Tests
```
[TEST] Generate configuration tests for <feature>
```

### Regression Tests
```
[TEST] Generate regression tests for <JIRA-ID>
```

---

## Important Notes

1. **Document Formats**: Only `.txt` and `.md` files are supported in Copilot chat. Convert Word/Excel/PDF documents to `.txt` or `.md` before attaching.

2. **Instructions File**: All detailed guidelines (coding standards, patterns, error handling, fixtures, markers, etc.) are defined in `.github/copilot-instructions-lean.md`. Copilot follows these automatically.

3. **OpenAPI Specs**: Located in `ai_api/api_specs/`. Can be updated from testbed using download scripts.
---

## Troubleshooting

**Q: Copilot not following patterns?**  
A: Ensure `.github/copilot-instructions-lean.md` exists in workspace root

**Q: Can't attach Word documents?**  
A: Convert to `.txt` format first (copy-paste content or use export feature)

**Q: Need to update OpenAPI spec?**  
A: Say `[API] Generate using testbed <testbed-name>` - Copilot will download latest spec

**Q: JIRA integration not working?**  
A: Ensure Atlassian MCP server is configured and accessible
