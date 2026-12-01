-- ========================================================================== --
--                              SYSTEM & CLIPBOARD                            --
-- ========================================================================== --
vim.opt.clipboard = "unnamedplus"        -- Sync Neovim yank/paste with the Windows clipboard
vim.g.termfeatures = { osc52 = false }   -- Disable OSC52 clipboard (prevents slowdowns/hangs on Windows terminals)
vim.opt.swapfile = false                 -- Disable .swp files (avoids W325 warnings; relies on manual/Git saves)
vim.opt.undofile = true                  -- Save undo history to disk so you can undo after reopening files

-- ========================================================================== --
--                                 UI & COLORS                                --
-- ========================================================================== --
vim.opt.termguicolors = true             -- Enable 24-bit true RGB colors
vim.opt.number = true                    -- Show absolute line number on the current line
vim.opt.relativenumber = true            -- Show relative line numbers above/below for fast jumps (e.g., 5j, 12k)
vim.opt.cursorline = false               -- Highlight the horizontal line your cursor is currently on
vim.opt.wrap = false                     -- Keep long lines on a single line (overridden in markdown.lua)
vim.opt.signcolumn = "yes"               -- Always show the left sign column so text doesn't shift around
vim.opt.scrolloff = 8                    -- Keep 8 lines visible above/below cursor when scrolling
vim.opt.splitright = true                -- Open vertical splits to the right
vim.opt.splitbelow = true                -- Open horizontal splits below
vim.opt.fillchars = { eob = " " }        -- Hide empty ~ lines cleanly without needing highlight overrides

-- vim.cmd("colorscheme desert")            -- Load the built-in 'desert' theme
-- vim.api.nvim_set_hl(0, "EndOfBuffer", { link = "Normal" }) -- Match empty ~ lines to the main background color

-- ========================================================================== --
--                            INDENTATION & TABS                              --
-- ========================================================================== --
vim.opt.tabstop = 2                      -- Number of visual spaces a <Tab> character counts for
vim.opt.shiftwidth = 2                   -- Number of spaces used for auto-indent and >> / <<
vim.opt.softtabstop = 2                  -- Number of spaces inserted/deleted when pressing <Tab> or <BS>
vim.opt.expandtab = true                 -- Convert <Tab> keypresses into spaces

-- ========================================================================== --
--                              SEARCH & WHITESPACE                           --
-- ========================================================================== --
vim.opt.ignorecase = true                -- Make searches case-insensitive by default...
vim.opt.smartcase = true                 -- ...unless your search includes an uppercase letter
vim.opt.hlsearch = false                 -- Don't leave old search matches highlighted after pressing <Enter>

vim.opt.list = false                     -- Toggle with `:set list!` when you want to inspect whitespace
vim.opt.listchars = {
  tab = "» ",
  trail = "•",
  nbsp = "␣",
  extends = "❯",
  precedes = "❮",
}


vim.pack.add({ "https://github.com/sainnhe/everforest" })

vim.opt.termguicolors = true
vim.opt.background = "dark"
vim.g.everforest_background = "hard"
vim.g.everforest_better_performance = 1
vim.g.everforest_enable_italic = 1

vim.cmd.colorscheme("everforest")

-- 3. Distinct heading colors using Everforest's official dark palette
local function set_everforest_headings()
  local headings = {
    ["@markup.heading.1.markdown"] = { fg = "#e67e80", bold = true }, -- Red
    ["@markup.heading.2.markdown"] = { fg = "#e69875", bold = true }, -- Orange
    ["@markup.heading.3.markdown"] = { fg = "#dbbc7f", bold = true }, -- Yellow
    ["@markup.heading.4.markdown"] = { fg = "#a7c080", bold = true }, -- Green
    ["@markup.heading.5.markdown"] = { fg = "#83c092", bold = true }, -- Aqua
    ["@markup.heading.6.markdown"] = { fg = "#d699b6", bold = true }, -- Purple
  }

  for group, opts in pairs(headings) do
    vim.api.nvim_set_hl(0, group, opts)
  end
end

set_everforest_headings()
vim.api.nvim_create_autocmd("ColorScheme", {
  pattern = "everforest",
  callback = set_everforest_headings,
})
