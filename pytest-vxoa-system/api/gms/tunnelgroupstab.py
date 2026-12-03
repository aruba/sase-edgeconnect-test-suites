from .report import TabReport
import logging
from api.common.gmsrestsession import *


class TunnelgroupsTab(TabReport):
    def __init__(self,default_view=True):
        super(TunnelgroupsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_tunnel_groups']]

        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_tunnel_groups']
            self.tb(index=self.el['table hostname'])
        else:
            self.el = self.be.el['gms_manage_tunnel_groups']
            self.tb(index=self.el['table def_app_host'])
    
    def parseRest(self, rest_data):
        results = []
        for data in rest_data:
            results.append([data["name"]])
            if str(data["topology"]["topologyType"]) =="1":
                results.append("Mesh")
            elif str(data["topology"]["topologyType"]) =="2":
                results.append("Hub & Spoke")
            results.append(sorted(data["topology"]["hubs"]))
            results.append(data["useAllAvailableInterfaces"])
            results.append(data["crossConnect"])
            results.append(sorted(data["wanPorts"]))
        return results

    def manageparseRest(self):
        config_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        manage_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION) 
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        
        manage_list = {}
        for key,d in list(manage_data.items()):
            for data in config_data:
                if data["id"] == key:
                    manage_list[data["name"]] = []
                    for j in appliances:
                        for i in d:
                            if j["id"] == i:
                                manage_list[data["name"]].append(j['hostName'])

        return manage_list       
            
    
    def uirest(self):

        uidata = []
        name = self.be.select(ui_name=self.el['select def_tunnel_name']).options
        uidata.append(name)
        
        if self.be.radiobutton(ui_name=self.el['radiobutton def_mesh']).value == True:      
            uidata.append("Mesh")
            uidata.append([])
        else:
            uidata.append("Hub & Spoke")
            hubtext = self.be.icon(attr=self.el['icon input_hub']).text
            logging.info( "hublistname is %s" %hubtext)
            hub_name = hubtext.split('\n')
            logging.info("hub_name is %s" %hub_name)
            hubs_node = []
            for app in hub_name:
                if self.be.checkbox(ui_name=app,ignore_hidden=True).value == True:
                    spadata = self.be.checkbox(ui_name=app,ignore_hidden=True).loc.get_attribute('value')
                    hubs_node.append(spadata)
            uidata.append(sorted(hubs_node))

        uidata.append(self.be.radiobutton(ui_name=self.el['radiobutton def_con_interface']).value)
        uidata.append(self.be.checkbox(ui_name=self.el['checkbox def_con_interface']).value)
        
        if self.be.radiobutton(ui_name=self.el['radiobutton def_only_label'],axes='preceding-sibling',ignore_hidden =True).value == True:
            label_list = self.be.icon(attr=self.el['icon interface_label'],ignore_hidden =True,attr_partial=False).text
            logging.info( "labellist is %s" %label_list)
            label_list_name = label_list.split('\n')
            logging.info("label_list_name is %s" %label_list_name)
            a =[]
            for labelname in label_list_name:
                if self.be.checkbox(ui_name=labelname,section=self.be.icon(attr=self.el['icon interface_label'],ignore_hidden =True,attr_partial=False).xpath).value == True:
                    label_data =self.be.checkbox(ui_name=labelname).loc.get_attribute('value')
                    a.append(label_data)
            uidata.append(sorted(a))
        else:
            uidata.append([])
        return uidata
        
    def deltunnel(self):
        """
        delete all tunnel groups
        """
        textname = self.be.select(ui_name=self.el['select def_tunnel_name']).options
        for i in range(len(textname)):
            self.be.link(ui_name=self.el['link def_delete'],section=self.be.icon(attr=self.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
            self.be.button(ui_name=self.el['button delete'],section=self.be.icon(attr=self.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
            

