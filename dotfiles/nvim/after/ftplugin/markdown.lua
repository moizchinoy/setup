-- ~/.config/nvim/after/ftplugin/markdown.lua

-- 1. Visuals & Concealing (Clean reading view)
-- vim.opt_local.conceallevel = 2      -- Hide **, *, `, and URL syntax unless cursor is on the line
-- vim.opt_local.concealcursor = ""    -- Always reveal raw syntax when moving cursor onto a line

-- 2. Wrapping & Smart Lists
vim.opt_local.wrap = true               -- Soft-wrap long lines visually
vim.opt_local.linebreak = true          -- Wrap at word boundaries instead of mid-word
vim.opt_local.breakindent = true        -- Preserve indentation on wrapped lines
vim.opt_local.textwidth = 80            -- Target width when formatting with `gq`

-- Disable smartindent locally so it doesn't over-indent list items on <Enter>
vim.opt_local.smartindent = false
vim.opt_local.autoindent = true

vim.opt_local.tabstop = 2
vim.opt_local.shiftwidth = 2
vim.opt_local.softtabstop = 2
vim.opt_local.expandtab = true

-- Properly recognize bullet lists (-, *, +), blockquotes (>), and numbered lists (1., 1))
vim.opt_local.comments = "b:-,b:*,b:+,b:>,n:>"
vim.opt_local.formatlistpat = [[^\s*\(\d\+[\]:.)}\t ]\|[-*+]\)\s\+]]
vim.opt_local.formatoptions:append("ronj")

-- 4. Header Folding
vim.opt_local.foldenable = true
vim.opt_local.foldmethod = "expr"
vim.opt_local.foldexpr = "MarkdownFold()"
vim.opt_local.foldlevel = 99
vim.opt_local.foldtext = ""

-- 5. Writing & Navigation Helpers
vim.opt_local.spell = true          -- Enable built-in spellcheck (`]s` next typo, `z=` suggestions)
vim.opt_local.spelllang = "en_au"   -- Adjust to "en_us" or "en_gb" as preferred

