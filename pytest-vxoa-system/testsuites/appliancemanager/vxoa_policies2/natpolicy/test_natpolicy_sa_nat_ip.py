import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_sa_nat_ip
]
class TestNATpolicyMcSetActionsNATIP(FlowsHelpers,unittest.TestCase):
    """
    sel-1337:Verify set actions "NAT IP" works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs_info = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tunnels = self.__createSubTunnels()
        self.tunnel_ip = re.findall(r'Local IP address:(.*)', self.spsessions[1].execute('show tunnel brief'))[0].strip()
        self.src_nat = self.drive_data['nat_type'][1]
        self.nat_dir = self.drive_data['nat_direction']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.nat_ip_ob = ['auto', self.tunnel_ip, self.tb_para['SP2_APPIP'].strip()] + ([self.tb_para['SP4_APPIP'].strip()] if 'SP4_APPIP' in self.tb_para else [])
        self.nat_ip_ib = self.nat_ip_ob + ['tunnel']
        self.pri = self.drive_data['pri'][0]
        
        assert_true(Login(ApMgmGlobals.getOtherAppliance()).login())
        self.page = Nat()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))

    def test_natpolicy_sa_nat_ip(self):
        #### Test inbound ####
        
        # Create route policies on both sides with Destination as tunnel
        self.step.genStep("Enable nat and create route policies on both sides with Destination as tunnel.")
        for i,spsession in enumerate(self.spsessions):
            spsession.execute("system nat enable")
            deleteRoutePolicies(spsession)
            spsession.execute("route-map map1 10 match protocol ip any any")
            spsession.execute("route-map map1 10 set tunnel %s" % self.tunnels[i])
        
        # Verify NAT IP options are "auto", <sp_ip1>, <sp_ip2>, <tunnel_ip>, "tunnel" when direction is "inbound"
        self.step.genStep('Click icon of "Advanced Settings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Verify NAT IP options are %s when direction is inbound.' % self.nat_ip_ib)
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        self.page.tb.set(value={self.els['table nat_type']:self.src_nat, self.els['table nat_direction']:self.nat_dir[0]})
        options = self.page.be.select(section=self.page.tb.select(column=self.els['table nat_ip'])['loc']).options
        assert_equal(sorted(options), sorted(self.nat_ip_ib))
        
        # Create nat policy:
        # Protocol: icmp, IP/Subnet: <tgb_dp_ip/32>, NAT Type: source-nat, NAT Direction: inbound
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        self.step.genStep('Set Match Criteria: Protocol as icmp, IP/Subnet as IP address of tgb. Set Actions: NAT type as source-nat, NAT Direction as inbound.')
        summary = "Protocol icmp, Source IP/Subnet " + self.tgs_info[0]['datapath_ip'].strip() + '/' + '32'
        vals = {self.page.el['table priority']: self.pri,
                self.page.el['table hdr_match_criteria']: summary,
                self.page.el['table nat_type']: self.src_nat,
                self.page.el['table nat_direction']: self.nat_dir[0]}
        self.page.tb.set(value=vals)
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        
        # Test NAT IP: auto
        vals[self.els['table nat_ip']] = self.nat_ip_ib[0]
        self.auto_ips = list(self.nat_ip_ib)
        self.auto_ips.remove('auto')
        self.auto_ips.remove('tunnel')
        self.__testNATIP(vals)
        
        # Test NAT IP: <sp_ip1>,<tunnel_ip>
        sp_ips = [self.tb_para['SP2_APPIP'].strip(), self.tunnel_ip]
        for sp_ip in sp_ips:
            vals[self.page.el['table nat_ip']] = sp_ip
            self.__testNATIP(vals)
        
        # Test NAT IP: tunnel
        vals[self.page.el['table nat_ip']] = 'tunnel'
        self.__testNATIP(vals)
        
        #### Test outbound ####
        
        # Create route policies on both sides with Destination as pass-through
        self.step.genStep("Modify route policies on both sides with Destination as pass-through.")
        for i,spsession in enumerate(self.spsessions):
            spsession.execute("route-map map1 10 set pass-through shaped")
        
        # Verify NAT IP options are "auto", <sp_ip1>, <sp_ip2>, <tunnel_ip> when direction is "outbound"
        self.step.genStep('Verify NAT IP options are %s when direction is outbound.' % self.nat_ip_ob)
        vals[self.page.el['table hdr_match_criteria']] = "Protocol icmp, Source IP/Subnet " + self.tgs_info[1]['datapath_ip'].strip() + '/' + '32'
        vals[self.els['table nat_direction']] = self.nat_dir[1]
        self.page.tb.set(row=self.pri, value=vals)
        options = self.page.be.select(section=self.page.tb.select(column=self.els['table nat_ip'])['loc']).options
        assert_equal(sorted(options), sorted(self.nat_ip_ob))
        
        # Test NAT IP: auto
        vals[self.els['table nat_ip']] = self.nat_ip_ob[0]
        self.auto_ips = list(self.nat_ip_ob)
        self.auto_ips.remove('auto')
        self.__testNATIP(vals)
        
        # Test NAT IP: <sp_ip1>,<tunnel_ip>...
        sp_ips = [self.tb_para['SP2_APPIP'].strip(), self.tunnel_ip]
        for sp_ip in sp_ips:
            vals[self.page.el['table nat_ip']] = sp_ip
            self.__testNATIP(vals)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            pingAbort(self.tgs_info[0])
            pingAbort(self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            resetTunnel(self.spsessions, self.sps)
            self.deleteSubInterfaces(self.spsessions, self.sys_mode)
            list(map(lambda x: x.close(), self.spsessions))
            self.page.tb.delete()
            self.page.be.button(ui_name=self.els['button apply']).click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    
    def __createSubTunnels(self):
        deleteTunnel(self.spsessions)
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.interfaces = self.createSubInterfaces(self.spsessions, 1, self.sys_mode)
        tunnel1 = "%s_to_%s" % (self.interfaces[0][1], self.interfaces[1][1])
        self.spsessions[0].execute("interface tunnel %s create %s %s" % (tunnel1, self.interfaces[0][1], self.interfaces[1][1]))
        self.spsessions[0].execute("interface tunnel %s admin up" % tunnel1)
        tunnel2 = "%s_to_%s" % (self.interfaces[1][1], self.interfaces[0][1])
        self.spsessions[1].execute("interface tunnel %s create %s %s" % (tunnel2, self.interfaces[1][1], self.interfaces[0][1]))
        self.spsessions[1].execute("interface tunnel %s admin up" % tunnel2)
        self.verifyTunnelsUpCount(self.spsessions, 1)
        return [tunnel1, tunnel2]

    def __testNATIP(self, vals):
        # Modify NAT IP
        self.step.genStep("Modify nat policy: %s as NAT IP." % vals[self.page.el['table nat_ip']])
        self.page.tb.set(row=self.pri, value=vals)
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
    
        # Generate icmp traffic
        self.step.genStep("Generate an icmp flow.")
        if vals[self.els['table nat_direction']] == self.nat_dir[0]:
            pinging(self.tgs_info[0], self.tgs_info[1])
            app = 'Icmp'
        else:
            self.tgs_info[1]['tgsess'].execute("ping www.google.com > /dev/null &")
            app = 'Google'
        time.sleep(10)
        
        # Verify traffic should be nated - NAT IP is correct in flow details
        self.step.genStep("Get spb flow detail from the Rest.")
        detail = self.getFlowDetailRest(col=3, val=app, other_app='yes')['NAT']['NAT']
        self.step.genInfo("Detail: %s." % detail)
        assert_equal(detail['Priority in Map'], self.pri)
        assert_equal(detail['NAT type'], vals[self.els['table nat_type']])
        assert_equal(detail['NAT direction'], vals[self.els['table nat_direction']])
        if vals[self.els['table nat_ip']] == 'auto':
            assert_true(detail['NAT IP'] in self.auto_ips)
        elif vals[self.els['table nat_ip']] == 'tunnel':
            assert_equal(detail['NAT IP'], self.tunnel_ip)
        else:
            assert_equal(detail['NAT IP'], vals[self.els['table nat_ip']])
        
        # Abort icmp traffic
        self.step.genStep("Abort icmp traffic.")
        pingAbort(self.tgs_info[0])
        pingAbort(self.tgs_info[1])
