from .report import TabReport
import logging
logger=logging.getLogger(__name__)

class ConfigurationWizard(TabReport):
    """
    Load configuration wizard tab from UI
    """
    def __init__(self):
        super(ConfigurationWizard, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_configuration_wizard']]
        self.el = self.be.el['gms_configuration_wizard']
        self.el_appliance = self.be.el['gms_configuration_wizard_step_1']
        self.el_deployment = self.be.el['gms_configuration_wizard_step_2']
        self.el_subnet = self.be.el['gms_configuration_wizard_step_3']
        self.el_overlay = self.be.el['gms_configuration_wizard_step_4']
        self.el_close = self.be.el['gms_configuration_wizard_step_5']

    def parseAppsetup(self,rest_data,get_one,group):
        results=[]
        results.append(rest_data['location']['address'])
        results.append(rest_data['location']['address2'])
        results.append(rest_data['location']['city'])
        results.append(rest_data['location']['state'])
        results.append(rest_data['location']['zipCode'])
        results.append(rest_data['location']['country'])
        results.append(rest_data['contact']['name'])
        results.append(rest_data['contact']['email'])
        results.append(get_one['hostName'])
        results.append(get_one['site'])
        if  get_one['networkRole'] == '2':
            results.append("Not a hub")
        else:
            results.append("Hub")
        results.append(get_one['serial'])
        groupid = get_one['groupId']
        logger.info("groupid: '%s'" % groupid)
        for data in group:
            if data['id'] == groupid:
                group_name = data['name']
                results.append(group_name)
                logger.info("results: '%s'" % results)
        return results

    def parseSubnet(self,rest_data):
        results=[]
        for entry in rest_data["subnets"]["entries"]:
            results.append([entry["prefix"],str(entry["metric"]),entry["local"],entry["advert"],entry["exclude"]])

        return results

    """
    Deployment
    """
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

    def configIfShaper(self, shapers):
        logger.info("Interface shapers: %s" % shapers)
        container_loc = self.be.icon(attr=self.el_deployment['icon ifbw_shaper'], ignore_hidden=True).loc
        i = 1
        for shaper in shapers:
            if isinstance(shaper, list):
                if shaper[0] is not None: self.be.inputbox(comment='Interface Shaper', num=i, section=container_loc).set(shaper[0])
                if shaper[1] is not None: self.be.inputbox(comment='Interface Shaper', num=i+1, section=container_loc).set(shaper[1])
            elif isinstance(shaper, int):
                self.be.inputbox(comment='Interface Shaper', num=i, section=container_loc).set(shaper)
            i += 2

    def configBridgeInterfaces(self, entries):
        '''
        Input: [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]], # bvi0
                [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]], # bvi1
                [[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw2,nat6,wanif6,nh6]]] # bvi2
        '''
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el_deployment['icon bridge_layout']).loc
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
                self.be.text(ui_name=self.el_deployment['text +bridge_interface'], section=container_loc).click()
            bdg_loc = container_loc.find_elements_by_xpath('.//div[@class="physicalIf"]')
            for n, sub_inf in enumerate(entry):
                if n == 0:
                    ip_addr_loc = self.be.text(ui_name=self.el_deployment['text +ip_addr'], section=bdg_loc[m])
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
                    nat_loc = sub_loc[n].find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                    nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                    if nat_on ^ sub_inf[6]: nat_loc.click()
                if sub_inf[8] is not None: self.be.inputbox(comment='Next Hop', num=nh_num, section=nh_loc).set(sub_inf[8])
                nh_num += 1

    def getBridgeProfileUI(self):
        '''
        return:[[[lanif1,lanlb1,ip_mask1,vlan1,wanlb1,fw1,nat1,wanif1,next_hop1],[lanif2,lanlb2,ip_mask2,vlan2,wanlb2,fw2,nat2,wanif2,next_hop2]], # bvi0
                 [[lanif3,lanlb3,ip_mask3,vlan3,wanlb3,fw3,nat3,wanif3,next_hop3],[lanif4,lanlb4,ip_mask4,vlan4,wanlb4,fw4,nat4,wanif4,next_hop4]], # bvi1
                 [[lanif5,lanlb5,ip_mask5,vlan5,wanlb5,fw5,nat5,wanif5,next_hop5],[lanif6,lanlb6,ip_mask6,vlan6,wanlb6,fw2,nat6,wanif6,next_hop6]]] # bvi2
        '''
        container_loc = self.be.icon(attr=self.el_deployment['icon bridge_layout']).loc
        nh_num = 1
        nh_loc = container_loc.find_element_by_xpath('.//div[@class="wanContainer"]')
        results = []
        for if_num,if_loc in enumerate(container_loc.find_elements_by_class_name('physicalIf')):
            bdg_results = []
            lanif = ''
            wanif = ''
            for sub_num,sub_loc in enumerate(if_loc.find_elements_by_class_name('interfaceRow')):
                if sub_num == 0:
                    lanif_loc = if_loc.find_element_by_class_name('lanSide')
                    wanif_loc = if_loc.find_element_by_class_name('wanInterface')
                    lanif = self.be.select(comment='LAN Inf', section=lanif_loc).value
                    wanif = self.be.select(comment='WAN Inf', section=wanif_loc).value
                lan_label = self.be.select(comment='LAN Label', num=1, section=sub_loc).value
                ip_mask = self.be.inputbox(comment='VLAN', num=1, section=sub_loc).value
                vlan = self.be.inputbox(comment='VLAN', num=2, section=sub_loc).value
                wan_label = self.be.select(comment='WAN Label', num=2, section=sub_loc).value
                fw = self.be.select(comment='Firewall', num=3, section=sub_loc).value
                nat_loc = sub_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                next_hop = self.be.inputbox(comment='Next Hop', num=nh_num, section=nh_loc).value
                nh_num += 1
                bdg_results.append([lanif, lan_label,ip_mask, vlan, wan_label, fw, nat_on, wanif,next_hop])
            results.append(bdg_results)
        logger.info("Bridge Profile from WebUI: %s" % results)
        return results


    def parseDeploymentBridgeRest(self, rest):
        '''
        Return: [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]], # bvi0
                 [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]], # bvi1
                 [[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw2,nat6,wanif6,nh6]]] # bvi2
        '''
        fw_label = {0:'Allow All',1:'Harden',2:'Stateful',3:'Stateful+SNAT'}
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
                        nat = nat_label[ips['brifs'][key]['behindNAT']]
                if_entry.append([lan_if,lan_label,ipmask,vlan,wan_label,firewall,nat,wan_if,next_hop])
            results.append(if_entry)
        return results

    def configRouterInterfaces(self, entries):
        '''
        Input: [[[if1,ipmask1,vlan1,nexthop1,label1],         [if2,ipmask2,vlan2,nexthop2,label2]],          # lan side
                [[if3,ipmask3,vlan3,nexthop3,label3,fw3,nat3],[if4,ipmask4,vlan4,nexthop4,label4,fw4,nat4]]] # wan side
        '''
        logger.info("Appliance IPs to set: %s" % entries)
        container_loc = self.be.icon(attr=self.el_deployment['icon router_layout']).loc
        side_loc = [container_loc.find_element_by_class_name('lanSide'), container_loc.find_element_by_class_name('wanSide')]
        nh_loc = [container_loc.find_element_by_class_name('lanContainer'), container_loc.find_element_by_class_name('wanContainer')]
        ip_vlan_map = [[3,1],[2,3]]
        if self.be.icon(attr=self.el_deployment['icon router_init'], section=container_loc).is_displayed():
            self.be.text(ui_name=self.el_deployment['text add'], section=side_loc[1]).click()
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
                    self.be.text(ui_name=self.el_deployment['text add'], section=side_loc[m]).click()
                    self.be.select(comment='Interface', section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).set(entry[0])
                else:
                    if_sub += 1
                    self.be.text(ui_name=self.el_deployment['text +ip_addr'], section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).click()
                sub_loc = side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceRow"][%s]' % (if_num,if_sub))
                if entry[1] is not None: self.be.inputbox(comment='IP/Mask', num=ip_vlan_map[m][0], section=sub_loc).set(entry[1])
                if entry[2] is not None: self.be.inputbox(comment='VLAN', num=ip_vlan_map[m][1], section=sub_loc).set(entry[2])
                if entry[3] is not None: self.be.inputbox(comment='Next Hop', num=n+1, section=nh_loc[m]).set(entry[3])
                if entry[4] is not None: self.be.select(comment='Label',num=1, section=sub_loc).set(entry[4])
                if m == 1 and entry[5] is not None: self.be.select(comment='Firewall',num=2, section=sub_loc).set(entry[5])
                if m == 1 and entry[6] is not None:
                    nat_loc = sub_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                    nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                    if nat_on ^ entry[6]: nat_loc.click()

    def parseRouterRest(self, rest):
        '''
        Return: [[[if1,ipmask1,vlan1,nexthop1,label1],         [if2,ipmask2,vlan2,nexthop2,label2]],          # lan side
                 [[if3,ipmask3,vlan3,nexthop3,label3,fw3,nat3],[if4,ipmask4,vlan4,nexthop4,label4,fw4,nat4]]] # wan side
        '''
        fw_label = {0:'Allow All',1:'Harden',2:'Stateful',3:'Stateful+SNAT'}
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
                    nat = nat_label[ips['behindNAT']]
                    wan_side.append([ifname, ipmask, vlan, next_hop, label, firewall, nat])
                else:
                    lan_side.append([ifname, ipmask, vlan, next_hop, label])
        logger.info("Appliance IPs from REST: %s" % [lan_side, wan_side])
        return [lan_side, wan_side]

    def getRouterProfileUI(self):
        '''
        Return: [[[if1,ipmask1,vlan1,nexthop1,label1],         [if2,ipmask2,vlan2,nexthop2,label2]],          # lan side
                 [[if3,ipmask3,vlan3,nexthop3,label3,fw3,nat3],[if4,ipmask4,vlan4,nexthop4,label4,fw4,nat4]]] # wan side
        '''
        container_loc = self.be.icon(attr=self.el_deployment['icon router_layout']).loc
        side_loc = [container_loc.find_element_by_class_name('lanSide'), container_loc.find_element_by_class_name('wanSide')]
        nh_side_loc = [container_loc.find_element_by_class_name('lanContainer'), container_loc.find_element_by_class_name('wanContainer')]
        vlan_map = [1, 3]
        ip_mask_map = [3, 2]
        results = []
        for m,s_loc in enumerate(side_loc):
            side_results = []
            nh_num = 1
            if m == 1 or 'initial' not in s_loc.get_attribute('class'):
                for if_num,ifs_loc in enumerate(s_loc.find_elements_by_class_name('physicalIf')):
                    ifname = self.be.select(comment='Interface', section=ifs_loc.find_element_by_class_name('interfaceSelector')).value
                    for sub_num,sub_loc in enumerate(ifs_loc.find_elements_by_class_name('interfaceRow')):
                        label = self.be.select(comment='Label', section=sub_loc).value
                        ipmask = self.be.inputbox(comment='ip mask', section=sub_loc, num=ip_mask_map[m]).value
                        vlan = self.be.inputbox(comment='VLAN', section=sub_loc, num=vlan_map[m]).value
                        nexthop = self.be.inputbox(comment='next hop', num=nh_num,section=nh_side_loc[m]).value
                        nh_num += 1
                        if m == 1:
                            fw = self.be.select(comment='Firewall',num=2, section=sub_loc).value
                            nat_loc = sub_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                            nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                            side_results.append([ifname, ipmask, vlan, nexthop, label, fw, nat_on])
                        else:
                            side_results.append([ifname, ipmask, vlan, nexthop, label])
            results.append(side_results)
        logger.info("Router Profile from WebUI: %s" % results)
        return results

    def parseRouterDHCPSettingsRestDhcpRelay(self, rest):
        results = []
        labels = self.parseLabels(rest)
        for ifs in rest['modeIfs']:
            for ips in ifs['applianceIPs']:
                if ips['lanSide']:
                    mode = ips['dhcpd']["type"]
                    destination = ips['dhcpd']["relay"]["dhcpserver"]
                    opt82 = ips['dhcpd']["relay"]["option82"]
                    opt82Policy = ips['dhcpd']["relay"]["option82_policy"]
                    results.append([mode,destination,opt82,opt82Policy])
        return results

    def configServerProfileUI(self, entries):
        '''
        Entries: [label,bw1,bw2]
        '''
        logger.info("Server Profile: %s" % entries)
        container_loc = self.be.icon(attr=self.el_deployment['icon server_layout']).loc
        ifbw_loc = self.be.icon(attr=self.el_deployment['icon ifbw_shaper'], ignore_hidden=True).loc
        self.be.select(comment='Label', section=container_loc).set(entries[0])
        self.be.inputbox(comment='Shaping', num=1, section=ifbw_loc).set(entries[1])
        self.be.inputbox(comment='Shaping', num=2, section=ifbw_loc).set(entries[2])

    def getServerProfileUI(self):
        '''
        resturn: [label,bw1,bw2]
        '''
        container_loc = self.be.icon(attr=self.el_deployment['icon server_layout']).loc
        ifbw_loc = self.be.icon(attr=self.el_deployment['icon ifbw_shaper'], ignore_hidden=True).loc
        label = self.be.select(comment='Label', section=container_loc).value
        ifbw1 = self.be.inputbox(comment='Shaping', num=1, section=ifbw_loc).value
        ifbw2 = self.be.inputbox(comment='Shaping', num=2, section=ifbw_loc).value
        results = [label, int(ifbw1),int(ifbw2)]
        logger.info("Bridge Profile from WebUI: %s" % results)
        return results

    def parseDeploymentServerRest(self,rest):
        '''
        resturn: [label,bw1,bw2]
        '''
        results = []
        labels = self.parseLabels(rest)
        nat_label = {'auto':True, 'none':False}
        label = labels[rest['modeIfs'][0]['applianceIPs'][0]['label']]
        bw1 = rest['modeIfs'][0]['applianceIPs'][0]['maxBW']['outbound']
        bw2 = rest['modeIfs'][0]['applianceIPs'][0]['maxBW']['inbound']
        results.append([label, bw1, bw2])
        return results
        
