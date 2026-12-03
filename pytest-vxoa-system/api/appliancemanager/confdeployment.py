from api.appliancemanager.appliancemgmt import ApplianceMgmt
import time
import logging
logger=logging.getLogger(__name__)

class ConfDeployment(ApplianceMgmt):
    def __init__(self):
        super(ConfDeployment, self).__init__(["Configuration", "Deployment"])
        self.el = self.be.el['vxoa_conf_deployment']
    
    def parseLabels(self, rest):
        results = {'': 'None'}
        for label in rest['sysConfig']['ifLabels']['lan']:
            results[label['id']] = label['name']
        for label in rest['sysConfig']['ifLabels']['wan']:
            results[label['id']] = label['name']
        return results
        
    def parseLANLabels(self, rest):
        results = ['None']
        for label in rest['sysConfig']['ifLabels']['lan']:
            results.append(label['name'])
        return results
        
    def parseWANLabels(self, rest):
        results = ['None']
        for label in rest['sysConfig']['ifLabels']['wan']:
            results.append(label['name'])
        return results
        
    def parseBridgeRest(self, rest):
        '''
        Return: [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]], # bvi0
                 [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]], # bvi1
                 [[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw2,nat6,wanif6,nh6]]] # bvi2
        '''
        fw_label = {0:'Allow All',1:'Harden',2:'Stateful'}
        nat_label = {'auto':True, 'none':False}
        results = []
        labels = self.parseLabels(rest)
        for ifs in rest['modeIfs']:
            if_entry = []
            for ips in ifs['applianceIPs']:
                ipmask = "%s/%s" % (ips['ip'], ips['mask'])
                vlan = ips['vlan'] if 'vlan' in ips else ''
                next_hop = ips['wanNexthop']
                for key in ips['brifs']:
                    if ips['brifs'][key]['lanSide']:
                        lan_if = key
                        lan_label = labels[ips['brifs'][key]['label']]
                    if ips['brifs'][key]['wanSide']:
                        wan_if = key
                        wan_label = labels[ips['brifs'][key]['label']]
                        firewall = fw_label[ips['brifs'][key]['harden']]
                        nat = ips['brifs'][key]['behindNAT']
                        if nat in list(nat_label.keys()): nat = nat_label[ips['brifs'][key]['behindNAT']]
                if_entry.append([lan_if,lan_label,ipmask,vlan,wan_label,firewall,nat,wan_if,next_hop])
            results.append(if_entry)
        logger.info("Appliance IPs from REST: %s" % results)
        return results
    
    def parseRouterRest(self, rest):
        '''
        Return: [[[if1,ipmask1,vlan1,nexthop1,label1],         [if2,ipmask2,vlan2,nexthop2,label2]],          # lan side
                 [[if3,ipmask3,vlan3,nexthop3,label3,fw3,nat3],[if4,ipmask4,vlan4,nexthop4,label4,fw4,nat4]]] # wan side
        '''
        fw_label = {0:'Allow All',1:'Harden',2:'Stateful'}
        nat_label = {'auto':True, 'none':False}
        lan_side = []
        wan_side = []
        labels = self.parseLabels(rest)
        for ifs in rest['modeIfs']:
            for ips in ifs['applianceIPs']:
                ifname = ifs['ifName']
                ipmask = "%s/%s" % (ips['ip'], ips['mask'])
                vlan = str(ips['vlan']) if 'vlan' in ips else ''
                label = labels[ips['label']]
                next_hop = '' if ips['wanNexthop'] == '0.0.0.0' else ips['wanNexthop']
                if 'wanSide' in ips and ips['wanSide']:
                    firewall = fw_label[ips['harden']]
                    nat = ips['behindNAT']
                    if nat in list(nat_label.keys()): nat = nat_label[ips['behindNAT']]
                    wan_side.append([ifname, ipmask, vlan, next_hop, label, firewall, nat])
                else:
                    lan_side.append([ifname, ipmask, vlan, next_hop, label])
        logger.info("Appliance IPs from REST: %s" % [lan_side, wan_side])
        return [lan_side, wan_side]
    
    def parseServerRest(self, rest):
        '''
        Return: [label, nat]
        '''
        nat_label = {'auto':True, 'none':False}
        labels = self.parseLabels(rest)
        entry = rest['modeIfs'][0]['applianceIPs'][0]
        nat = entry['behindNAT']
        if nat in list(nat_label.keys()): nat = nat_label[entry['behindNAT']]
        return [labels[entry['label']], nat]
    
    def configBridgeInterfaces(self, entries):
        '''
        Input: [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]], # bvi0
                [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]], # bvi1
                [[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw2,nat6,wanif6,nh6]]] # bvi2
        '''
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon bridge_layout']).loc
        for i in range(100):
            deletex_loc = container_loc.find_elements_by_class_name('deleteX')
            if len(deletex_loc) < 2:
                break
            else:
                deletex_loc[-1].click()
        nh_num = 1
        nh_loc = container_loc.find_element_by_xpath('.//div[@class="wanContainer"]')
        for m, entry in enumerate(entries):
            if m:
                self.be.text(ui_name=self.el['text +bridge_interface'], section=container_loc).click()
            bdg_loc = container_loc.find_elements_by_xpath('.//div[@class="physicalIf"]')
            for n, sub_inf in enumerate(entry):
                if n == 0:
                    ip_addr_loc = self.be.text(ui_name=self.el['text +ip_addr'], section=bdg_loc[m])
                    for ip_addr_num in range(len(entry) - 1):
                        ip_addr_loc.click()
                    lanif_loc = bdg_loc[m].find_element_by_class_name('lanSide')
                    wanif_loc = bdg_loc[m].find_element_by_class_name('wanInterface')
                    if sub_inf[0] is not None: self.be.select(comment='LAN Inf', section=lanif_loc).set(sub_inf[0])
                    if sub_inf[7] is not None: self.be.select(comment='WAN Inf', section=wanif_loc).set(sub_inf[7])
                sub_loc = bdg_loc[m].find_elements_by_xpath('.//div[@class="interfaceRow"]')
                if sub_inf[1] is not None: self.be.select(comment='LAN Label', num=1, section=sub_loc[n]).set(sub_inf[1])
                if sub_inf[2] is not None: self.be.inputbox(comment='IP/Mask', num=1, section=sub_loc[n]).set(sub_inf[2])
                if sub_inf[3] is not None: self.be.inputbox(comment='VLAN', num=2, section=sub_loc[n]).set(sub_inf[3])
                if sub_inf[4] is not None: self.be.select(comment='WAN Label', num=2, section=sub_loc[n]).set(sub_inf[4])
                if sub_inf[5] is not None: self.be.select(comment='Firewall', num=3, section=sub_loc[n]).set(sub_inf[5])
                if sub_inf[6] is not None:
                    nat_locs = nh_loc.find_elements_by_class_name('natContainer')
                    self.__configNAT(nat_locs[nh_num - 1], sub_inf[6])
                if sub_inf[8] is not None: self.be.inputbox(comment='Next Hop', num=nh_num, section=nh_loc).set(sub_inf[8])
                nh_num += 1
    
    def configRouterInterfaces(self, entries):
        '''
        Input: [[[if1,ipmask1,vlan1,nexthop1,label1],         [if2,ipmask2,vlan2,nexthop2,label2]],          # lan side
                [[if3,ipmask3,vlan3,nexthop3,label3,fw3,nat3],[if4,ipmask4,vlan4,nexthop4,label4,fw4,nat4]]] # wan side
        '''
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon router_layout']).loc
        side_loc = [container_loc.find_element_by_class_name('lanSide'), container_loc.find_element_by_class_name('wanSide')]
        nh_loc = [container_loc.find_element_by_class_name('lanContainer'), container_loc.find_element_by_class_name('wanContainer')]
        ip_vlan_map = [[3,1],[2,3]]
        if self.be.icon(attr=self.el['icon router_init'], section=container_loc).is_displayed():
            self.be.text(ui_name=self.el['text +add'], section=side_loc[1]).click()
        else:
            for i in range(50):
                deletex_loc = container_loc.find_elements_by_class_name('deleteX')
                if len(deletex_loc) == 1:
                    break
                elif deletex_loc[-1].is_displayed():
                    deletex_loc[-1].click()
                else:
                    deletex_loc[-2].click()
        for m,side_entries in enumerate(entries):
            if_name = ''
            if_num = 0
            if_sub = 0
            for n,entry in enumerate(side_entries):
                if m == 1 and if_num == 0:
                    if_name = entry[0]
                    if_num += 1
                    if_sub = 1
                    self.be.select(comment='Interface', section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).set(entry[0])
                elif entry[0] != if_name:
                    if_name = entry[0]
                    if_num += 1
                    if_sub = 1
                    self.be.text(ui_name=self.el['text +add'], section=side_loc[m]).click()
                    self.be.select(comment='Interface', section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).set(entry[0])
                else:
                    if_sub += 1
                    self.be.text(ui_name=self.el['text +ip_addr'], section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).click()
                sub_loc = side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceRow"][%s]' % (if_num,if_sub))
                if entry[1] is not None: self.be.inputbox(comment='IP/Mask', num=ip_vlan_map[m][0], section=sub_loc).set(entry[1])
                if entry[2] is not None: self.be.inputbox(comment='VLAN', num=ip_vlan_map[m][1], section=sub_loc).set(entry[2])
                if entry[3] is not None: self.be.inputbox(comment='Next Hop', num=n+1, section=nh_loc[m]).set(entry[3])
                if entry[4] is not None: self.be.select(comment='Label',ignore_hidden=True, section=sub_loc).set(entry[4])
                if m == 1 and entry[5] is not None: self.be.select(comment='Firewall',num=3, section=sub_loc).set(entry[5])
                if m == 1 and entry[6] is not None:
                    nat_locs = nh_loc[m].find_elements_by_class_name('natContainer')
                    self.__configNAT(nat_locs[n], entry[6])
    
    def __configNAT(self, nat_loc, nat):
        spans = nat_loc.find_elements_by_tag_name('span')
        if (spans[0].is_displayed() and nat == True) or (spans[1].is_displayed() and nat == False):
            return
        nat_loc.click()
        time.sleep(2)
        divsec = self.be.icon(attr=self.el['icon natdlg'], ignore_hidden=True).xpath
        if nat == False:
            self.be.radiobutton(ui_name=self.el['radiobutton not_nat'], section=divsec).set(True)
        elif nat == True:
            self.be.radiobutton(ui_name=self.el['radiobutton nat_auto'], section=divsec).set(True)
        else:
            self.be.radiobutton(section=divsec, num=3).set(True)
            self.be.inputbox(section=divsec).set(nat)
        self.be.button(ui_name=self.el['button ok'], section=divsec).click()
    
    def configServerInterfaces(self, entries):
        '''
        Input: [label, nat]
        '''
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon server_layout']).loc
        self.be.select(comment='Label', section=container_loc).set(entries[0])
        nat_loc = container_loc.find_element_by_class_name('natContainer')
        self.__configNAT(nat_loc, entries[1])
    
    def configIfShaper(self, shapers):
        logger.info("Interface shapers: %s" % shapers)
        container_loc = self.be.icon(attr=self.el['icon ifbw_shaper'], ignore_hidden=True).loc
        i = 1
        for shaper in shapers:
            if isinstance(shaper, list):
                if shaper[0] is not None: self.be.inputbox(comment='Interface Shaper', num=i, section=container_loc).set(shaper[0])
                if shaper[1] is not None: self.be.inputbox(comment='Interface Shaper', num=i+1, section=container_loc).set(shaper[1])
            elif isinstance(shaper, int):
                self.be.inputbox(comment='Interface Shaper', num=i, section=container_loc).set(shaper)
            i += 2
    
    def getIfShaper(self):
        container_loc = self.be.icon(attr=self.el['icon ifbw_shaper'], ignore_hidden=True).loc
        shapers = []
        for shaper_loc in container_loc.find_elements_by_class_name('ifShapers'):
            ob = self.be.inputbox(num=1,section=shaper_loc).value
            ib = self.be.inputbox(num=2,section=shaper_loc).value
            shapers.append([int(ob.replace(',','')),int(ib.replace(',',''))])
        return shapers
    
    def waitForReboot(self):
        reboot_dialog = self.be.icon(attr=self.el['icon reboot_dialog'], comment='Reboot dialog')
        i = 0
        while(reboot_dialog.is_existed() and i < 20):
            time.sleep(30)
            i += 1
        time.sleep(30)
        return i < 20
