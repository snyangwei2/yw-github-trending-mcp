# 📦 Publishing Guide - yw-github-trending-mcp

Complete guide to publish your MCP server to PyPI and Smithery marketplace.

---

## 🎯 Current Status

✅ **Code Complete** - All 135 tests passing
✅ **Git Repository** - https://github.com/snyangwei2/yw-github-trending-mcp
✅ **Package Built** - `dist/` directory ready
✅ **Local Testing** - Installation verified

🔜 **Next Steps** - PyPI & Smithery publication

---

## 📝 Step 1: PyPI Account Setup

### 1.1 Create PyPI Account (if needed)

1. Visit: https://pypi.org/account/register/
2. Fill in your details
3. Verify your email address

### 1.2 Generate API Token

1. Login to https://pypi.org
2. Go to: **Account Settings** → **API tokens**
3. Click **"Add API token"**
4. Settings:
   - **Token name**: `yw-github-trending-mcp-upload`
   - **Scope**: "Entire account" (for first-time publish)
5. **IMPORTANT**: Copy the token immediately (format: `pypi-AgEIcH...`)
6. You won't be able to see it again!

### 1.3 Configure Token on Your Machine

```bash
# Create PyPI config file
cat > ~/.pypirc << 'EOF'
[pypi]
username = __token__
password = pypi-PASTE_YOUR_TOKEN_HERE
EOF

# Secure the file
chmod 600 ~/.pypirc
```

Replace `pypi-PASTE_YOUR_TOKEN_HERE` with your actual token.

---

## 🚀 Step 2: Publish to PyPI

### Option A: Using the Automated Script (Recommended)

```bash
cd /Users/tal/works/yw-github-trending-mcp

# Run the publish script
./scripts/publish.sh
```

The script will:
1. ✅ Run all tests
2. ✅ Check package validity
3. ✅ Ask for confirmation
4. ✅ Upload to PyPI

### Option B: Manual Publishing

```bash
cd /Users/tal/works/yw-github-trending-mcp

# 1. Final test run
pytest -v

# 2. Check package
twine check dist/*

# 3. Upload to PyPI
twine upload dist/*
```

### 2.1 Verify Publication

Wait 2-5 minutes for PyPI to process, then:

```bash
# Check the package page
open https://pypi.org/project/yw-github-trending-mcp/

# Test installation in a clean environment
python -m venv test_env
source test_env/bin/activate  # or `test_env\Scripts\activate` on Windows
pip install yw-github-trending-mcp
yw-github-trending-mcp --help
deactivate
```

---

## 🏪 Step 3: Register on Smithery Marketplace

### 3.1 Prepare for Submission

Ensure your package is live on PyPI first (Step 2 complete).

### 3.2 Submit to Smithery

1. **Visit Smithery Submission Page**
   - URL: https://smithery.ai/submit
   - (Check Smithery documentation for the exact submission process)

2. **Fill in the Form**
   - **Package Name**: `yw-github-trending-mcp`
   - **PyPI URL**: `https://pypi.org/project/yw-github-trending-mcp/`
   - **GitHub Repository**: `https://github.com/snyangwei2/yw-github-trending-mcp`
   - **Description**: "Discover trending GitHub repositories with keyword filtering, focused on MCP and skill-related projects"

3. **Upload Metadata**
   - Upload file: `/Users/tal/works/yw-github-trending-mcp/smithery.json`

4. **Submit for Review**
   - Review time: Usually 1-3 business days
   - You'll receive email notification

### 3.3 Verify Listing

Once approved:
- Search for "github-trending" or "mcp" on Smithery
- Verify your server appears in results
- Check the installation instructions are correct

---

## 🧪 Step 4: Claude Desktop Integration Testing

### 4.1 Locate Config File

**macOS:**
```bash
open ~/Library/Application\ Support/Claude/
# Edit: claude_desktop_config.json
```

**Windows:**
```powershell
explorer %APPDATA%\Claude\
# Edit: claude_desktop_config.json
```

### 4.2 Add MCP Server Configuration

If file doesn't exist, create it. Add or update:

```json
{
  "mcpServers": {
    "github-trending": {
      "command": "python",
      "args": ["-m", "github_trending_mcp"]
    }
  }
}
```

**Pro Tip**: If you use a virtual environment, use the full path to python:

```json
{
  "mcpServers": {
    "github-trending": {
      "command": "/path/to/venv/bin/python",
      "args": ["-m", "github_trending_mcp"]
    }
  }
}
```

### 4.3 Restart Claude Desktop

1. Completely quit Claude Desktop (not just close window)
2. Reopen Claude Desktop
3. Wait for initialization

### 4.4 Test Queries

Try these queries in Claude:

```
1. "Show me trending MCP servers on GitHub"
2. "Find trending skill-related repositories from this week"
3. "What are the most popular Python MCP projects?"
4. "Search for trending repositories about 'model context protocol'"
```

### 4.5 Verify Output

Expected response format:

```markdown
# GitHub Trending Repositories

Found 3 repositories matching keywords: mcp, skill

## 1. owner/repo-name
**URL:** https://github.com/owner/repo-name
**Description:** ...
**Language:** Python
**Stars:** 1,234 (+50 today)
**Forks:** 89
**Matched Keywords:** mcp
  - 'mcp' found in: name
```

---

## 🐛 Troubleshooting

### Issue: "twine: command not found"

```bash
pip install twine
```

### Issue: "Invalid or non-existent authentication"

- Check `~/.pypirc` exists
- Verify token format: `pypi-...` (not spaces or line breaks)
- Try generating a new token

### Issue: "Package already exists"

- If you need to update: bump version in `pyproject.toml`
- Rebuild: `python -m build`
- Upload new version: `twine upload dist/*`

### Issue: Claude Desktop doesn't see the server

1. Check config file syntax (valid JSON)
2. Verify python command works: `python -m github_trending_mcp`
3. Check Claude Desktop logs:
   - macOS: `~/Library/Logs/Claude/`
   - Windows: `%APPDATA%\Claude\logs\`

### Issue: MCP Inspector testing

Test the server directly:

```bash
npx @modelcontextprotocol/inspector python -m github_trending_mcp
```

This opens a web interface to test tools manually.

---

## 📊 Success Checklist

- [ ] PyPI token configured in `~/.pypirc`
- [ ] Tests passing: `pytest -v`
- [ ] Package checked: `twine check dist/*`
- [ ] Uploaded to PyPI: `twine upload dist/*`
- [ ] Verified on PyPI: https://pypi.org/project/yw-github-trending-mcp/
- [ ] Tested installation: `pip install yw-github-trending-mcp`
- [ ] Submitted to Smithery
- [ ] Claude Desktop configured
- [ ] Tested in Claude Desktop
- [ ] 🎉 Project complete!

---

## 📞 Need Help?

- **PyPI Issues**: https://pypi.org/help/
- **Smithery Support**: Check Smithery documentation
- **MCP Protocol**: https://modelcontextprotocol.io/
- **GitHub Issues**: https://github.com/snyangwei2/yw-github-trending-mcp/issues

---

## 🎓 What You've Built

**yw-github-trending-mcp** is a production-ready MCP server that:

✨ Scrapes GitHub Trending pages
✨ Filters by intelligent keywords (mcp, skill, etc.)
✨ Integrates seamlessly with Claude Desktop
✨ Provides rich, actionable information
✨ Has 135 passing tests (100% model coverage)
✨ Follows MCP best practices

**Congratulations on building and shipping a real MCP server!** 🚀
