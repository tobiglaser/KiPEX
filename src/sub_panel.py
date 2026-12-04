import wx



class SubPanel(wx.Panel):
    def __init__(self, parent: wx.Window, text: str = "", choices: list[str] = [], second_choices: dict[str, list[str]] = {}) -> None:
        super().__init__(parent)
        self.border: wx.StaticBoxSizer = wx.StaticBoxSizer(wx.VERTICAL, self, text)
        self.top_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.border.Add(self.top_sizer, 1, wx.EXPAND)
        self.bottom_sizer = None
        self.SetSizer(self.border)
        self.combobox = wx.ComboBox(self.border.GetStaticBox(), style=wx.CB_READONLY | wx.CB_SORT, value="", choices=choices)
        self.top_sizer.Add(self.combobox, 1, wx.ALL | wx.EXPAND, 5)
        self.second_coices = second_choices

        self.combobox2 = None
        if second_choices:
            self.combobox2 = wx.ComboBox(self.border.GetStaticBox(), style=wx.CB_READONLY | wx.CB_SORT, value="")
            self.combobox.Bind(wx.EVT_COMBOBOX, self.on_component_select)
            self.combobox2.Disable()
            self.top_sizer.Add(self.combobox2, 1, wx.ALL | wx.EXPAND, 5)
        
        self.close_button = wx.BitmapButton.NewCloseButton(self.border.GetStaticBox(), self.Id)
        self.top_sizer.Add(self.close_button, 0, wx.ALL | wx.EXPAND, 5)

        if len(choices) == 1:
            self.combobox.SetSelection(0)
            command_event = wx.CommandEvent(wx.EVT_COMBOBOX.typeId)
            command_event.SetEventObject(self.combobox)
            wx.PostEvent(self.combobox, command_event)

    def on_component_select(self, event: wx.Event):
        if not self.combobox2: return
        self.combobox2.Enable()
        component = self.combobox.GetStringSelection()
        self.combobox2.SetItems(self.second_coices[component])
        if len(self.second_coices[component]) == 1:
            self.combobox2.SetSelection(0)
            command_event = wx.CommandEvent(wx.EVT_COMBOBOX.typeId)
            command_event.SetEventObject(self.combobox2)
            wx.PostEvent(self.combobox2, command_event)
        else:
            self.combobox2.SetValue("")
        event.Skip()


    def expand_options(self, left: list[str], right: list[str], callback = None) -> None:
        if not self.bottom_sizer:
            self.bottom_sizer = wx.BoxSizer(wx.HORIZONTAL)
            self.border.Add(self.bottom_sizer, 1, wx.EXPAND)
            self.left_combobox = wx.ComboBox(self.border.GetStaticBox(), value="", choices=left, style=wx.CB_READONLY | wx.CB_SORT)
            self.bottom_sizer.Add(self.left_combobox, 1, wx.ALL | wx.EXPAND, 5)
            self.bottom_sizer.Add(wx.StaticText(self.border.GetStaticBox(), label=" - "), 0, wx.ALIGN_CENTER)
            self.right_combobox = wx.ComboBox(self.border.GetStaticBox(), value="", choices=right, style=wx.CB_READONLY | wx.CB_SORT)
            self.bottom_sizer.Add(self.right_combobox, 1, wx.ALL | wx.EXPAND, 5)
            self.bottom_sizer.AddSpacer(self.close_button.GetSize().Width + 2 * 5)
            if len(left) == 1:
                self.left_combobox.SetSelection(0)
                self.left_combobox.Disable()
            if len(right) == 1:
                self.right_combobox.SetSelection(0)
                self.right_combobox.Disable()
            if len(left) == 1 and len(right) == 1:
                command_event = wx.CommandEvent(wx.EVT_COMBOBOX.typeId)
                command_event.SetEventObject(self.right_combobox)
                wx.PostEvent(self.right_combobox, command_event)
        else:
            self.reduce_options()
            self.expand_options(left, right)
        if callback:
            self.left_combobox.Bind(wx.EVT_COMBOBOX, callback)
            self.right_combobox.Bind(wx.EVT_COMBOBOX, callback)

    def reduce_options(self) -> None:
        if self.bottom_sizer:
            while self.bottom_sizer.GetChildren():
                self.bottom_sizer.Remove(0)
            self.border.Remove(self.bottom_sizer)
            self.bottom_sizer = None



if __name__ == "__main__":
    app = wx.App()
    frame = wx.Frame(None)
    #sw = wx.ScrolledWindow(frame)
    sw = wx.Panel(frame)
    bs = wx.BoxSizer(wx.VERTICAL)
    sw.SetSizer(bs)
    p1 = SubPanel(sw, "Net", ["Z", "Y", "X"])
    bs.Add(p1, 0, wx.ALL | wx.EXPAND, 5)
    p2 = SubPanel(sw, "Net", ["Z", "Y", "X"], {"X": ["1"], "Y": ["1", "2"], "Z": ["1", "2", "3"]})
    bs.Add(p2, 0, wx.ALL | wx.EXPAND, 5)
    p2.expand_options(["A", "B"], ["C", "D"])

    frame.Show()
    app.MainLoop()