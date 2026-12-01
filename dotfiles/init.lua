-- Leader key (set before keymaps)
vim.g.mapleader = " "
vim.g.maplocalleader = " "

-- Line numbers & UI
vim.opt.number = true          -- Show line numbers
vim.opt.relativenumber = true  -- Relative line numbers for easier jumps
vim.opt.signcolumn = "yes"     -- Keep sign column open to prevent text shifting
vim.opt.termguicolors = true   -- Enable 24-bit RGB colors
vim.opt.cursorline = true      -- Highlight the current line

-- Tabs & indentation
vim.opt.expandtab = true               -- Convert tabs to spaces
vim.opt.shiftwidth = 2                 -- Spaces per indentation level
vim.opt.tabstop = 2                    -- Spaces per tab character
vim.opt.smartindent = true             -- Auto-indent new lines
vim.g.markdown_recommended_style = 0   -- Keep 2-space indent in Markdown

-- Search behavior
vim.opt.ignorecase = true      -- Case-insensitive search...
vim.opt.smartcase = true       -- ...unless search contains uppercase letters
vim.opt.hlsearch = false       -- Don't keep search matches highlighted

-- System & splits
vim.opt.clipboard = "unnamedplus" -- Sync with system clipboard
vim.opt.undofile = true        -- Save undo history across sessions
vim.opt.splitright = true      -- Open vertical splits to the right
vim.opt.splitbelow = true      -- Open horizontal splits below
vim.opt.mouse = "a"            -- Enable mouse support

local termfeatures = vim.g.termfeatures or {}
termfeatures.osc52 = false
vim.g.termfeatures = termfeatures

-- Basic keymaps
vim.keymap.set("n", "<leader>w", "<cmd>w<cr>", { desc = "Save file" })
vim.keymap.set("n", "<leader>q", "<cmd>q<cr>", { desc = "Quit" })
vim.keymap.set("n", "<leader>e", "<cmd>Ex<cr>", { desc = "Open built-in file explorer" })
vim.keymap.set("i", '"', '""<Left>', { noremap = true })
vim.keymap.set("i", '{', '{}<Left>', { noremap = true })
vim.keymap.set("i", '[', '[]<Left>', { noremap = true })

-- Automatically run :TSUpdate when nvim-treesitter updates
vim.api.nvim_create_autocmd("PackChanged", {
  callback = function(ev)
    if ev.data.spec.name == "nvim-treesitter" and ev.data.kind == "update" then
      if not ev.data.active then
        vim.cmd.packadd("nvim-treesitter")
      end
      vim.cmd("TSUpdate")
    end
  end,
})

-- Install and load plugins
vim.pack.add({
  "https://github.com/catppuccin/nvim",
  { src = "https://github.com/nvim-treesitter/nvim-treesitter", version = "main" },
})
vim.cmd.packadd("nvim-treesitter")

-- Apply colorscheme
vim.cmd.colorscheme("catppuccin-frappe")

-- Install missing Tree-sitter parsers only if not already installed
local parsers = { "python", "markdown", "markdown_inline", "json" }
local installed = require("nvim-treesitter").get_installed()
local missing = vim.tbl_filter(function(p)
  return not vim.tbl_contains(installed, p)
end, parsers)

if #missing > 0 then
  require("nvim-treesitter").install(missing)
end

-- Global fold defaults
vim.opt.foldenable = true
vim.opt.foldlevel = 99
vim.opt.foldlevelstart = 99

-- Enable Tree-sitter highlighting and folding
vim.api.nvim_create_autocmd("FileType", {
  pattern = { "python", "markdown", "json" },
  callback = function(args)
    vim.treesitter.start(args.buf)
    vim.opt_local.foldmethod = "expr"
    vim.opt_local.foldexpr = "v:lua.vim.treesitter.foldexpr()"
  end,
})

vim.o.autowriteall = true
