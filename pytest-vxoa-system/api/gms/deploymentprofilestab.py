from .report import TabReport
import logging, time
logger=logging.getLogger(__name__)

class DeploymentProfiles(TabReport):
    def __init__(self):
        super(DeploymentProfiles, self).__init__()
        self.el = self.be.el['gms_deployment_profiles']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_deployment_profiles']]

    def addProfile(self, name):
        section = self.be.icon(attr=self.el['icon tab_content_container']).xpath
        self.be.text(ui_name=self.el['text add'], section=section).click(1)
        self.be.inputbox(ui_name=self.el['inputbox pro_name'], section=self.el['section add_profile']).set(name)
        self.be.button(ui_name=self.el['button save'], section=self.el['section add_profile']).click(1)
        self.waitWaitingDialogInvisiable()

    def delProfile(self, name=None):
        section = self.be.icon(attr=self.el['icon tab_content_container']).xpath
        while(self.be.text(ui_name=self.el['text delete'], section=section).is_displayed()):
            if name:
                self.be.select(ui_name=self.el['select def_profile_name'], section=section).set(name)
                name = None
            self.be.text(ui_name=self.el['text delete'], section=section).click(1)
            self.be.button(ui_name=self.el['button delete'], section=self.el['section del_profile']).click(1)
            self.waitWaitingDialogInvisiable()

    def configBridgeProfile(self, entries):
        '''
        Entries:[[[lanif1,lanlb1,vlan1,wanlb1,fw1,nat1,wanif1],[lanif2,lanlb2,vlan2,wanlb2,fw2,nat2,wanif2]], # bvi0
                 [[lanif3,lanlb3,vlan3,wanlb3,fw3,nat3,wanif3],[lanif4,lanlb4,vlan4,wanlb4,fw4,nat4,wanif4]], # bvi1
                 [[lanif5,lanlb5,vlan5,wanlb5,fw5,nat5,wanif5],[lanif6,lanlb6,vlan6,wanlb6,fw2,nat6,wanif6]]] # bvi2
        '''
        logger.info("Bridge Profile: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon bridge_layout']).loc
        for i in range(50):
            deletex_loc = container_loc.find_elements_by_class_name('deleteX')
            if len(deletex_loc) < 2:
                break
            else:
                deletex_loc[-1].click()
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
                    if sub_inf[6] is not None: self.be.select(comment='WAN Inf', section=wanif_loc).set(sub_inf[6])
                sub_loc = bdg_loc[m].find_elements_by_xpath('.//div[@class="interfaceRow"]')
                if sub_inf[1] is not None: self.be.select(comment='LAN Label', num=1, section=sub_loc[n]).set(sub_inf[1])
                if sub_inf[2] is not None: self.be.inputbox(comment='VLAN', num=2, section=sub_loc[n]).set(sub_inf[2])
                if sub_inf[3] is not None: self.be.select(comment='WAN Label', num=2, section=sub_loc[n]).set(sub_inf[3])
                if sub_inf[4] is not None: self.be.select(comment='Firewall', num=3, section=sub_loc[n]).set(sub_inf[4])
                if sub_inf[5] is not None:
                    nat_loc = sub_loc[n].find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                    nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                    if nat_on ^ sub_inf[5]: nat_loc.click()

    def configRouterProfile(self, entries):
        '''
        Entries:[[[if1,vlan1,label1],         [if2,vlan2,label2]],          # lan side
                 [[if3,vlan3,label3,fw3,nat3],[if4,vlan4,label4,fw4,nat4]]] # wan side
        '''
        logger.info("Router Profile: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon router_layout']).loc
        side_loc = [container_loc.find_element_by_class_name('lanSide'), container_loc.find_element_by_class_name('wanSide')]
        vlan_map = [1, 3]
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
                    self.be.text(ui_name=self.el['text add'], section=side_loc[m]).click()
                    self.be.select(comment='Interface', section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).set(entry[0])
                else:
                    if_sub += 1
                    self.be.text(ui_name=self.el['text +ip_addr'], section=side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceSelector"]' % if_num)).click()
                sub_loc = side_loc[m].find_element_by_xpath('.//div[@class="physicalIf"][%s]//div[@class="interfaceRow"][%s]' % (if_num,if_sub))
                if entry[1] is not None: self.be.inputbox(comment='VLAN', num=vlan_map[m], section=sub_loc).set(entry[1])
                if entry[2] is not None: self.be.select(comment='Label', section=sub_loc).set(entry[2])
                if m == 1 and entry[3] is not None: self.be.select(comment='Firewall',num=2, section=sub_loc).set(entry[3])
                if m == 1 and entry[4] is not None:
                    nat_loc = sub_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                    nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                    if nat_on ^ entry[4]: nat_loc.click()

    def configServerProfile(self, entries):
        '''
        Entries: [label,nat]
        '''
        logger.info("Server Profile: %s" % entries)
        container_loc = self.be.icon(attr=self.el['icon server_layout']).loc
        self.be.select(comment='Label', section=container_loc).set(entries[0])
        nat_loc = container_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
        nat_on = 'natIconOn' in nat_loc.get_attribute('class')
        if nat_on ^ entries[1]: nat_loc.click()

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

    def getRouterProfile(self):
        container_loc = self.be.icon(attr=self.el['icon router_layout']).loc
        side_loc = [container_loc.find_element_by_class_name('lanSide'), container_loc.find_element_by_class_name('wanSide')]
        vlan_map = [1, 3]
        results = []
        for m,s_loc in enumerate(side_loc):
            side_results = []
            if m == 1 or 'initial' not in s_loc.get_attribute('class'):
                for if_num,ifs_loc in enumerate(s_loc.find_elements_by_class_name('physicalIf')):
                    ifname = self.be.select(comment='Interface', section=ifs_loc.find_element_by_class_name('interfaceSelector')).value
                    for sub_num,sub_loc in enumerate(ifs_loc.find_elements_by_class_name('interfaceRow')):
                        label = self.be.select(comment='Label', section=sub_loc).value
                        vlan = self.be.inputbox(comment='VLAN', section=sub_loc, num=vlan_map[m]).value
                        if m == 1:
                            fw = self.be.select(comment='Firewall',num=2, section=sub_loc).value
                            nat_loc = sub_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                            nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                            side_results.append([ifname, vlan, label, fw, nat_on])
                        else:
                            side_results.append([ifname, vlan, label])
            results.append(side_results)
        logger.info("Router Profile from WebUI: %s" % results)
        return results

    def getBridgeProfile(self):
        container_loc = self.be.icon(attr=self.el['icon bridge_layout']).loc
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
                vlan = self.be.inputbox(comment='VLAN', num=2, section=sub_loc).value
                wan_label = self.be.select(comment='WAN Label', num=2, section=sub_loc).value
                fw = self.be.select(comment='Firewall', num=3, section=sub_loc).value
                nat_loc = sub_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                bdg_results.append([lanif, lan_label, vlan, wan_label, fw, nat_on, wanif])
            results.append(bdg_results)
        logger.info("Bridge Profile from WebUI: %s" % results)
        return results

    def getServerProfile(self):
        container_loc = self.be.icon(attr=self.el['icon server_layout']).loc
        label = self.be.select(comment='Label', section=container_loc).value
        nat_loc = container_loc.find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
        nat_on = 'natIconOn' in nat_loc.get_attribute('class')
        results = [label, nat_on]
        logger.info("Bridge Profile from WebUI: %s" % results)
        return results
    
    def getDHCPSettingsRestNoDhcp(self, rest_data,name):
        results = []
        profile = [x for x in rest_data if x['name'] == name][0]
        for ifs in profile['config']['modeIfs']:
            for ips in ifs['applianceIPs']:
                if ips['lanSide']:
                    results.append(ips['dhcpd']["type"])
        return results
    
    def getDHCPSettingsRestDhcpRelay(self, rest_data,name):
        results = []
        profile = [x for x in rest_data if x['name'] == name][0]
        for ifs in profile['config']['modeIfs']:
            for ips in ifs['applianceIPs']:
                if ips['lanSide']:
                    mode = ips['dhcpd']["type"]
                    destination = ips['dhcpd']["relay"]["dhcpserver"]
                    opt82 = ips['dhcpd']["relay"]["option82"]
                    opt82Policy = ips['dhcpd']["relay"]["option82_policy"]
                    results.append([mode,destination,opt82,opt82Policy])
        return results
        
    def getDHCPSettingsRestDhcpServer(self, rest_data,name):
        results = []
        profile = [x for x in rest_data if x['name'] == name][0]
        for ifs in profile['config']['modeIfs']:
            for ips in ifs['applianceIPs']:
                if ips['lanSide']:
                    mode = ips['dhcpd']["type"]
                    mask = ips['dhcpd']["server"]["mask"]
                    startOffset = ips['dhcpd']["server"]["startOffset"]
                    endOffset = ips['dhcpd']["server"]["endOffset"]
                    defaultLease = ips['dhcpd']["server"]["defaultLease"]
                    maxLease = ips['dhcpd']["server"]["maxLease"]
                    defGwEnable = ips['dhcpd']["server"]["defGwEnable"]
                    dns = ips['dhcpd']["server"]["dns"]
                    ntpd = ips['dhcpd']["server"]["ntpd"]
                    netbios = ips['dhcpd']["server"]["netbios"]
                    netbiosNodeType = ips['dhcpd']["server"]["netbiosNodeType"]
                    results.append([mode,mask,startOffset,endOffset,defaultLease,maxLease,defGwEnable,dns,ntpd,netbios,netbiosNodeType])
        return results
