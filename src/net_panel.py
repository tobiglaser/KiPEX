import wx
from typing import Any
from gui_circuit_model import GuiCircuitModel

def emptycb(event: wx.Event):
    print("placeholder")

class NetPanel(wx.Panel):
    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent=parent)
        sizer = wx.StaticBoxSizer(wx.HORIZONTAL, self, "Net Selection")
        net_box = sizer.GetStaticBox()
        self.net_list = wx.ListBox(net_box, choices=[], style=wx.LB_MULTIPLE)
        preset_sizer = wx.StaticBoxSizer(orient=wx.HORIZONTAL, parent=net_box, label="Quick Selection")
        preset_box = preset_sizer.GetStaticBox()
        all_button = wx.Button(preset_box, label="All")
        all_button.Bind(wx.EVT_BUTTON, self.on_all)
        none_button = wx.Button(preset_box, label="None")
        none_button.Bind(wx.EVT_BUTTON, self.on_none)
        named_button = wx.Button(preset_box, label="Named")
        named_button.Bind(wx.EVT_BUTTON, self.on_named)
        preset_sizer.Add(all_button, 1, wx.LEFT | wx.TOP | wx.BOTTOM, 5)
        preset_sizer.Add(none_button, 1, wx.ALL, 5)
        preset_sizer.Add(named_button, 1, wx.RIGHT | wx.TOP | wx.BOTTOM, 5)
        
        left_sizer = wx.BoxSizer(wx.VERTICAL)
        left_sizer.Add(self.net_list, 1, wx.EXPAND | wx.ALL, 10)
        left_sizer.Add(preset_sizer, 0, wx.EXPAND | wx.BOTTOM | wx.LEFT | wx.RIGHT, 10)
        sizer.Add(left_sizer, 1, wx.EXPAND)
        
        addsub_sizer = wx.BoxSizer(wx.VERTICAL)
        addsub_sizer.AddStretchSpacer(4)
        right_button = wx.Button(net_box, label="->")
        right_button.Bind(wx.EVT_BUTTON, self.on_add)
        addsub_sizer.Add(right_button)
        addsub_sizer.AddStretchSpacer(1)
        left_button = wx.Button(net_box, label="<-")
        left_button.Bind(wx.EVT_BUTTON, self.on_remove)
        addsub_sizer.Add(left_button)
        addsub_sizer.AddStretchSpacer(4)
        wx.CallAfter(lambda: addsub_sizer.AddSpacer(preset_sizer.GetSize().GetHeight()))
        sizer.Add(addsub_sizer, 0, wx.EXPAND)

        self.plot_list = wx.ListBox(net_box, choices=[], style=wx.LB_SINGLE)
        self.plot_list.Bind(wx.EVT_LISTBOX, self.on_sel_net)
        right_sizer = wx.BoxSizer(wx.VERTICAL)
        right_sizer.Add(self.plot_list, 1, wx.EXPAND | wx.ALL, 10)
        ud_sizer = wx.StaticBoxSizer(wx.HORIZONTAL, net_box, "Port Selection")
        ud_box = ud_sizer.GetStaticBox()
        
        self.swap_button = wx.Button(ud_box, label="⇆")
        self.swap_button.Bind(wx.EVT_BUTTON, self.on_swap)
        self.swap_button.Disable()
        self.combo_source = wx.ComboBox(ud_box, value="", choices = [])
        self.combo_source.Bind(wx.EVT_COMBOBOX, self.on_port_combo)
        self.combo_source.Disable()
        self.combo_sink = wx.ComboBox(ud_box, value="", choices = [])
        self.combo_sink.Bind(wx.EVT_COMBOBOX, self.on_port_combo)
        self.combo_sink.Disable()
        ud_sizer.Add(self.combo_source, 1, wx.TOP | wx.BOTTOM | wx.LEFT, 5)
        ud_sizer.Add(self.swap_button, 0, wx.ALL, 5)
        ud_sizer.Add(self.combo_sink, 1, wx.TOP | wx.BOTTOM | wx.RIGHT, 5)
        
        right_sizer.Add(ud_sizer, 0, wx.EXPAND | wx.BOTTOM | wx.LEFT | wx.RIGHT, 10)
        sizer.Add(right_sizer, 1, wx.EXPAND)
        self.SetSizer(sizer)
        self.init_net_pads()

    def init_net_pads(self) -> None:
        gcm = GuiCircuitModel.get_instance()
        nets = gcm.get_nets()
        self.nets = nets
        self.net_list.SetItems(nets)
        self.portdict = {}
        for net in nets:
            pads = gcm.get_pads_in_net(net)
            if len(pads) < 2:
                continue
            self.portdict[net] = {}
            self.portdict[net]["source"] = pads[0]
            self.portdict[net]["sink"] = pads[1]

    def on_add(self, event: Any) -> None:
        all = self.net_list.GetStrings()
        selections = self.net_list.GetSelections()
        
        new = self.plot_list.GetStrings()
        for item in selections:
            new.append(all[item])
        self.plot_list.Set(new)
        self.plot_list.SetSelection(len(new)-1)
        evt = wx.CommandEvent(wx.EVT_LISTBOX.typeId, self.plot_list.GetId())
        self.plot_list.GetEventHandler().ProcessEvent(evt)
        
        for item in reversed(selections):
            all.remove(all[item])
        self.net_list.Set(all)

    def on_remove(self, event: Any) -> None:
        all = self.plot_list.GetStrings()
        selections = self.plot_list.GetSelections()

        new = self.net_list.GetStrings()
        for item in selections:
            new.append(all[item])
        
        new.sort(key=self.nets.index)
        self.net_list.Set(new)
        
        for item in reversed(selections):
            all.remove(all[item])
        self.plot_list.Set(all)

        self.combo_source.Clear()
        self.combo_source.Disable()
        self.combo_sink.Clear()
        self.combo_source.Disable()
        self.swap_button.Disable()

    def on_sel_net(self, event: wx.Event) -> None:
        warn = " ⚠️"
        sel = self.plot_list.GetSelection()
        if sel == -1 : return
        all = self.plot_list.GetStrings()
        net = all[sel].removesuffix(warn)
        port = self.portdict[net]
        gcm = GuiCircuitModel.get_instance()
        pads = gcm.get_pads_in_net(net)
        self.combo_source.Enable()
        self.combo_source.SetItems(pads)
        self.combo_source.SetValue(port["source"])
        self.combo_sink.Enable()
        self.combo_sink.SetItems(pads)
        self.combo_sink.SetValue(port["sink"])
        self.swap_button.Enable()
        evt = wx.CommandEvent(wx.EVT_COMBOBOX.typeId, self.plot_list.GetId())
        self.plot_list.GetEventHandler().ProcessEvent(evt)

    def on_port_combo(self, event: wx.Event) -> None:
        warn = " ⚠️"
        sel = self.plot_list.GetSelection()
        str = self.plot_list.GetStringSelection()
        source = self.combo_source.Value
        sink = self.combo_sink.Value
        self.portdict[str.removesuffix(warn)]["source"] = source
        self.portdict[str.removesuffix(warn)]["sink"] = sink
        if source == sink and not str.endswith(warn):
            self.plot_list.SetString(sel, f"{str}{warn}")
        else:
            self.plot_list.SetString(sel, str.removesuffix(warn))

    def on_swap(self, event: wx.Event) -> None:
        warn = " ⚠️"
        str = self.plot_list.GetStringSelection()
        source = self.combo_source.Value
        sink = self.combo_sink.Value
        self.combo_source.SetValue(sink)
        self.combo_sink.SetValue(source)

        self.portdict[str.removesuffix(warn)]["source"] = sink
        self.portdict[str.removesuffix(warn)]["sink"] = source

    def on_all(self, event: wx.Event) -> None:
        nets = self.net_list.GetStrings()
        for net in nets:
            self.net_list.SetStringSelection(net)
            self.on_add(None)
    
    def on_none(self, event: wx.Event) -> None:
        nets = self.plot_list.GetStrings()
        for net in nets:
            self.plot_list.SetStringSelection(net)
            self.on_remove(None)

    def on_named(self, event: wx.Event) -> None:
        nets = self.net_list.GetStrings()
        for net in nets:
            if net and not net.startswith("Net-(") and not net.startswith("unconnected-("):
                self.net_list.SetStringSelection(net)
                self.on_add(None)




if __name__ == "__main__":
    from kipy import KiCad
    GuiCircuitModel.from_KiCad(KiCad().get_board())
    app = wx.App()
    frame = wx.Frame(None)
    panel = NetPanel(frame)
    sizer = wx.BoxSizer()
    sizer.Add(panel, 1, wx.EXPAND)
    frame.SetSizer(sizer)
    frame.Fit()
    frame.Show()
    app.MainLoop()