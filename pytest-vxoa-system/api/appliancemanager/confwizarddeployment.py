from api.appliancemanager.confwizard import InitConfWizard
import logging,time
logger=logging.getLogger(__name__)

class ConfWizardDeployment(InitConfWizard):
    def __init__(self):
        super(ConfWizardDeployment, self).__init__()
        self.el = self.be.el['vxoa_conf_wizard_deployment_mode']
        self.el.update(self.be.el['vxoa_conf_wizard_common'])
        self.nextToCfgTab(self.el['text step7_desc'])
    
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
        Return: [[[lanlabel1,ipmask1,vlan1,nexthop1,wanlabel1],[lanlabel2,ipmask2,vlan2,nexthop2,wanlabel2]], # bvi0
                 [[lanlabel3,ipmask3,vlan3,nexthop3,wanlabel3],[lanlabel4,ipmask4,vlan4,nexthop4,wanlabel4]]] # bvi1
        '''
        results = []
        labels = self.parseLabels(rest)
        for ifs in rest['modeIfs']:
            if_entry = []
            for ips in ifs['applianceIPs']:
                ipmask = "%s/%s" % (ips['ip'], ips['mask'])
                vlan = ips['vlan'] if 'vlan' in ips else ''
                next_hop = ips['wanNexthop']
                for key in ips['brifs']:
                    if ips['brifs'][key]['lanSide']: lan_label = labels[ips['brifs'][key]['label']]
                    if ips['brifs'][key]['wanSide']: wan_label = labels[ips['brifs'][key]['label']]
                if_entry.append([lan_label, ipmask, vlan, next_hop, wan_label])
            results.append(if_entry)
        logger.info("Appliance IPs from REST: %s" % results)
        return results
    
    def parseRouterRest(self, rest):
        '''
        Return: [[[if1,ipmask1,vlan1,nexthop1,label1],[if2,ipmask2,vlan2,nexthop2,label2]], # lan side
                 [[if3,ipmask3,vlan3,nexthop3,label3],[if4,ipmask4,vlan4,nexthop4,label4]]] # wan side
        '''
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
                if_entry = [ifname, ipmask, vlan, next_hop, label]
                if 'wanSide' in ips and ips['wanSide']:
                    wan_side.append(if_entry)
                else:
                    lan_side.append(if_entry)
        logger.info("Appliance IPs from REST: %s" % [lan_side, wan_side])
        return [lan_side, wan_side]
    
    def parseServerRest(self, rest):
        '''
        Return: [label, ipmask, nexthop]
        '''
        labels = self.parseLabels(rest)
        entry = rest['modeIfs'][0]['applianceIPs'][0]
        ipmask = "%s/%s" % (entry['ip'], entry['mask'])
        return [labels[entry['label']], ipmask, entry['wanNexthop']]
    
    def configBridgeInterfaces(self, entries):
        '''
        Entries: [[[lanlabel1,ipmask1,vlan1,nexthop1,wanlabel1],[lanlabel2,ipmask2,vlan2,nexthop2,wanlabel2]], # bvi0
                  [[lanlabel3,ipmask3,vlan3,nexthop3,wanlabel3],[lanlabel4,ipmask4,vlan4,nexthop4,wanlabel4]]] # bvi1
        '''
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon bridge_layout']).loc
        for i in range(50):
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
                sub_loc = bdg_loc[m].find_elements_by_xpath('.//div[@class="interfaceRow"]')
                if sub_inf[0] is not None: self.be.select(comment='LAN Label', num=1, section=sub_loc[n]).set(sub_inf[0])
                if sub_inf[1] is not None: self.be.inputbox(comment='IP/Mask', num=1, section=sub_loc[n]).set(sub_inf[1])
                if sub_inf[2] is not None: self.be.inputbox(comment='VLAN', num=2, section=sub_loc[n]).set(sub_inf[2])
                if sub_inf[3] is not None: self.be.inputbox(comment='Next Hop', num=nh_num, section=nh_loc).set(sub_inf[3])
                if sub_inf[4] is not None: self.be.select(comment='WAN Label', num=2, section=sub_loc[n]).set(sub_inf[4])
                nh_num += 1
    
    def configRouterInterfaces(self, entries):
        '''
        Entries: [[[if1,ipmask1,vlan1,nexthop1,label1],[if2,ipmask2,vlan2,nexthop2,label2]], # lan side
                  [[if3,ipmask3,vlan3,nexthop3,label3],[if4,ipmask4,vlan4,nexthop4,label4]]] # wan side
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
    
    def configServerInterfaces(self, entries):
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon server_layout']).loc
        self.be.select(comment='Label', section=container_loc).set(entries[0])
    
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
    
    def waitForReboot(self):
        reboot_dialog = self.be.icon(attr=self.el['icon reboot_dialog'], comment='Reboot dialog')
        i = 0
        while(reboot_dialog.is_existed() and i < 80):
            time.sleep(15)
            i += 1
        return i < 80
