import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_edit_validation
]
class TestDeploymentTabSummaryEditValidation(unittest.TestCase):
    """
    Validations for Deployment - Summary tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = DeploymentTab(True)
        self.report.vel = self.report.be.el['vxoa_conf_deployment']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def test_DeploymentTabSummaryEditValidation(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_summary'])
        self.report.be.button(ui_name=self.report.el['button def_summary']).click(1)
        
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=self.edit_section)
        sec = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).xpath
        self.step.genStep("Get original configuration from rest")
        orig_dict = applianceGet(RestURL.DEPLOYMENT)
        max_bandwidth = orig_dict['scalars']['maxWanBandwidth']
        orig_config = self.__parseBridgeRest(orig_dict)
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.10/24" % prefix1
        ip2 = "%s.20/24" % prefix1
        vlan1 = str(random.randint(1,4094))
        nh1 = "%s.10" % prefix1
        nh2 = "%s.1" % prefix1
        self.__configIfShaper([max_bandwidth])
        
        self.step.genStep("Input some invalid values to IP Address")
        for neg in negValue("number", [0,255], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.__configBridgeInterfaces([[[None,None,neg,None,None,None,None,None,None]]])
            apply_btn.click(1)
            assert_true(msg_bar.is_displayed())
            self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        self.__configBridgeInterfaces([[[None,None,orig_config[0][0][2],None,None,None,None,None,None]]])
        
        self.step.genStep("Input some invalid values to VLAN")
        for neg in negValue("number", [1,4094], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.__configBridgeInterfaces([[[None,None,None,neg,None,None,None,None,None]]])
            apply_btn.click(1)
            msg = self.report.vel['text invalid_vlan_range_msg']
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, msg)
            self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        self.__configBridgeInterfaces([[[None,None,None,orig_config[0][0][3],None,None,None,None,None]]])
        
        self.step.genStep("Input some invalid values to WAN Next Hop")
        for neg in negValue("number", [0,255], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.__configBridgeInterfaces([[[None,None,None,None,None,None,None,None,neg]]])
            apply_btn.click(1)
            assert_true(msg_bar.is_displayed())
            self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        self.__configBridgeInterfaces([[[None,None,None,None,None,None,None,None,orig_config[0][0][8]]]])
        
        self.step.genStep("Input some invalid values to Max Bandwidth")
        for neg in negValue("number", [1,max_bandwidth], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.be.inputbox(ui_name=self.report.vel['inputbox total_outbound'],ignore_hidden=True,section=sec).set(neg)
            if isinstance(neg, str):
                msg = self.report.vel['text invalid_bw_char_msg']
            else:
                apply_btn.click(1)
                self.report.waitWaitingDialogInvisiable()
                msg = self.report.vel['text invalid_bw_range_msg'] % max_bandwidth if neg > 0 else self.report.vel['text invalid_bw_range_msg2']
            assert_true(msg_bar.is_displayed())
            assert_true((msg_bar.text == msg) or (msg in msg_bar.text))
            self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        self.report.be.inputbox(ui_name=self.report.vel['inputbox total_outbound'],ignore_hidden=True,section=sec).set(max_bandwidth)
        
        self.step.genStep("Input the same IPs to two interfaces")
        self.__configBridgeInterfaces([[[None,None,ip1,None,None,None,None,None,nh2],[None,None,ip1,None,None,None,None,None,nh2]]])
        self.__configIfShaper([max_bandwidth/2,max_bandwidth/2])
        apply_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_true(self.report.vel['text invalid_dup_appip'] % nh1 in msg_bar.text)
        self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Input the same IPs to Interface and WAN Next-hop")
        self.__configBridgeInterfaces([[[None,None,ip1,None,None,None,None,None,nh1]]])
        apply_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_true(self.report.vel['text invalid_appip_wannh'] % nh1 in msg_bar.text)
        self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Input IP Address and WAN next-hop that are not in the same subnet")
        self.__configBridgeInterfaces([[[None,None,orig_config[0][0][2],None,None,None,None,None,nh1]]])
        apply_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_true(self.report.vel['text invalid_wan_nexthop'] % (orig_config[0][0][2], nh1) in msg_bar.text)
        self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Add a new vlan with the same subnet")
        self.__configBridgeInterfaces([[[None,None,ip1,'',None,None,None,None,nh2],[None,None,ip1,vlan1,None,None,None,None,nh2]]])
        self.__configIfShaper([max_bandwidth/2,max_bandwidth/2])
        apply_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_true(self.report.vel['text invalid_same_subnets'] % (nh1, nh1), msg_bar.text)
        self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Input 2 IPs with the same vlans")
        self.__configBridgeInterfaces([[[None,None,orig_config[0][0][2],vlan1,None,None,None,None,orig_config[0][0][8]],[None,None,ip1,vlan1,None,None,None,None,nh2]]])
        self.__configIfShaper([max_bandwidth/2,max_bandwidth/2])
        apply_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_true(self.report.vel['text invalid_vlan_unique'] % vlan1 in msg_bar.text)
        self.report.be.icon(attr=self.common_el['icon global_msg_close'], section=msg_bar.xpath).click()
    
    def __parseLabels(self, rest):
        results = {'': 'None'}
        for label in rest['sysConfig']['ifLabels']['lan']:
            results[label['id']] = label['name']
        for label in rest['sysConfig']['ifLabels']['wan']:
            results[label['id']] = label['name']
        return results
    
    def __parseBridgeRest(self, rest):
        '''
        Return: [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]], # bvi0
                 [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]], # bvi1
                 [[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw2,nat6,wanif6,nh6]]] # bvi2
        '''
        fw_label = {0:'Allow All',1:'Harden',2:'Stateful'}
        nat_label = {'auto':True, 'none':False}
        results = []
        labels = self.__parseLabels(rest)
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
        self.step.genInfo("Appliance IPs from REST: %s" % results)
        return results
        
    def __configIfShaper(self, shapers):
        self.step.genInfo("Interface shapers: %s" % shapers)
        container_loc = self.report.be.icon(attr=self.report.vel['icon ifbw_shaper'], ignore_hidden=True).loc
        i = 1
        for shaper in shapers:
            if isinstance(shaper, list):
                if shaper[0] is not None: self.report.be.inputbox(comment='Interface Shaper', num=i, section=container_loc).set(shaper[0])
                if shaper[1] is not None: self.report.be.inputbox(comment='Interface Shaper', num=i+1, section=container_loc).set(shaper[1])
            elif isinstance(shaper, int):
                self.report.be.inputbox(comment='Interface Shaper', num=i, section=container_loc).set(shaper)
            i += 2
    
    def __configBridgeInterfaces(self, entries):
        '''
        Input: [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]], # bvi0
                [[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]], # bvi1
                [[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw2,nat6,wanif6,nh6]]] # bvi2
        '''
        self.step.genInfo("Appliance IPs to set: %s" % entries)
        container_loc = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).loc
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
                self.report.be.text(ui_name=self.report.vel['text +bridge_interface'], section=container_loc).click()
            bdg_loc = container_loc.find_elements_by_xpath('.//div[@class="physicalIf"]')
            for n, sub_inf in enumerate(entry):
                if n == 0:
                    ip_addr_loc = self.report.be.text(ui_name=self.report.vel['text +ip_addr'], section=bdg_loc[m])
                    for ip_addr_num in range(len(entry) - 1):
                        ip_addr_loc.click()
                    lanif_loc = bdg_loc[m].find_element_by_class_name('lanSide')
                    wanif_loc = bdg_loc[m].find_element_by_class_name('wanInterface')
                    if sub_inf[0] is not None: self.report.be.select(comment='LAN Inf', section=lanif_loc).set(sub_inf[0])
                    if sub_inf[7] is not None: self.report.be.select(comment='WAN Inf', section=wanif_loc).set(sub_inf[7])
                sub_loc = bdg_loc[m].find_elements_by_xpath('.//div[@class="interfaceRow"]')
                if sub_inf[1] is not None: self.report.be.select(comment='LAN Label', num=1, section=sub_loc[n]).set(sub_inf[1])
                if sub_inf[2] is not None: self.report.be.inputbox(comment='IP/Mask', num=1, section=sub_loc[n]).set(sub_inf[2])
                if sub_inf[3] is not None: self.report.be.inputbox(comment='VLAN', num=2, section=sub_loc[n]).set(sub_inf[3])
                if sub_inf[4] is not None: self.report.be.select(comment='WAN Label', num=2, section=sub_loc[n]).set(sub_inf[4])
                if sub_inf[5] is not None: self.report.be.select(comment='Firewall', num=3, section=sub_loc[n]).set(sub_inf[5])
                if sub_inf[6] is not None:
                    nat_loc = sub_loc[n].find_element_by_class_name('NATIcon').find_element_by_tag_name('span')
                    nat_on = 'natIconOn' in nat_loc.get_attribute('class')
                    if nat_on ^ sub_inf[6]: nat_loc.click()
                if sub_inf[8] is not None: self.report.be.inputbox(comment='Next Hop', num=nh_num, section=nh_loc).set(sub_inf[8])
                nh_num += 1
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
