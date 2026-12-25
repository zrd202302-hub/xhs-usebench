using System;
using System.Drawing;
using System.IO;
using System.Text;
using System.Windows.Forms;

namespace XhsDesktop
{
    public class MainForm : Form
    {
        private readonly TextBox txtTitle;
        private readonly TextBox txtBody;
        private readonly CheckBox chkAutoSave;
        private readonly Label lblStatus;
        private readonly string statePath;

        public MainForm(string statePath)
        {
            this.statePath = statePath;
            Text = "XHS 桌面便签 | AIHT 2027";
            Width = 760;
            Height = 560;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(247, 251, 255);
            Font = new Font("Microsoft YaHei UI", 11F);
            TopMost = true;

            var heading = new Label
            {
                Text = "XHS 桌面便签",
                Font = new Font("Microsoft YaHei UI", 22F, FontStyle.Bold),
                ForeColor = Color.FromArgb(21, 39, 66),
                AutoSize = true,
                Location = new Point(35, 24)
            };
            var subtitle = new Label
            {
                Text = "本地桌面任务沙盒 · 保存后写入 JSON 状态文件",
                ForeColor = Color.FromArgb(92, 107, 130),
                AutoSize = true,
                Location = new Point(38, 78)
            };
            var lblTitle = new Label { Text = "标题", AutoSize = true, Location = new Point(36, 125) };
            txtTitle = new TextBox
            {
                Name = "txtTitle", AccessibleName = "标题", AccessibleDescription = "便签标题",
                Location = new Point(38, 153), Width = 665, Height = 34
            };
            var lblBody = new Label { Text = "正文", AutoSize = true, Location = new Point(36, 203) };
            txtBody = new TextBox
            {
                Name = "txtBody", AccessibleName = "正文", AccessibleDescription = "便签正文",
                Location = new Point(38, 231), Width = 665, Height = 118,
                Multiline = true, ScrollBars = ScrollBars.Vertical, AcceptsReturn = true
            };
            chkAutoSave = new CheckBox
            {
                Name = "chkAutoSave", AccessibleName = "自动保存",
                Text = "自动保存", AutoSize = true, Location = new Point(38, 365)
            };
            var btnSave = new Button
            {
                Name = "btnSave", AccessibleName = "保存", Text = "保存",
                Location = new Point(498, 358), Width = 100, Height = 40,
                BackColor = Color.FromArgb(36, 99, 199), ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat
            };
            var btnClear = new Button
            {
                Name = "btnClear", AccessibleName = "清空", Text = "清空",
                Location = new Point(606, 358), Width = 98, Height = 40
            };
            lblStatus = new Label
            {
                Name = "lblStatus", AccessibleName = "保存状态",
                Text = "尚未保存", AutoSize = true, ForeColor = Color.FromArgb(173, 84, 20),
                Location = new Point(38, 426)
            };
            var hint = new Label
            {
                Text = "D01/D02 原生桌面任务：UIA 找到本窗口 → 填字段 / 勾选 → 点保存 → 读状态文件判分",
                ForeColor = Color.FromArgb(108, 122, 143), AutoSize = true, Location = new Point(38, 466)
            };

            Controls.AddRange(new Control[] {
                heading, subtitle, lblTitle, txtTitle, lblBody, txtBody,
                chkAutoSave, btnSave, btnClear, lblStatus, hint
            });

            btnSave.Click += delegate
            {
                string json = "{\"title\":" + JsonEsc(txtTitle.Text)
                    + ",\"body\":" + JsonEsc(txtBody.Text)
                    + ",\"autoSave\":" + (chkAutoSave.Checked ? "true" : "false")
                    + ",\"saved\":true}";
                File.WriteAllText(statePath, json, new UTF8Encoding(false));
                lblStatus.Text = "已保存";
                lblStatus.ForeColor = Color.FromArgb(15, 122, 103);
            };
            btnClear.Click += delegate
            {
                txtTitle.Text = "";
                txtBody.Text = "";
                chkAutoSave.Checked = false;
                lblStatus.Text = "尚未保存";
                lblStatus.ForeColor = Color.FromArgb(173, 84, 20);
            };
        }

        private static string JsonEsc(string value)
        {
            if (value == null) value = "";
            return "\"" + value.Replace("\\", "\\\\").Replace("\"", "\\\"")
                .Replace("\r", "\\r").Replace("\n", "\\n").Replace("\t", "\\t") + "\"";
        }

        [STAThread]
        public static void Main(string[] args)
        {
            string statePath = args.Length > 0
                ? args[0]
                : Path.Combine(Path.GetTempPath(), "xhs_desktop_state.json");
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm(statePath));
        }
    }
}
