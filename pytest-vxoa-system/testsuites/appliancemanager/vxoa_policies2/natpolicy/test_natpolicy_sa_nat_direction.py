import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_sa_nat_direction
]
class TestNATpolicyMcSetActionsNATDirection(FlowsHelpers,unittest.TestCase):
    """
    sel-1334:Verify set actions "NAT Direction" works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login(ApMgmGlobals.getOtherAppliance()).login())
        self.page = Nat()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))
        self.tgs_info = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.no_nat = self.drive_data['nat_type'][0]
        self.src_nat = self.drive_data['nat_type'][1]
        self.nat_dir = self.drive_data['nat_direction']
        self.pri = self.drive_data['pri'][0]
        resetTunnel(self.spsessions, self.sps)

    def test_natpolicy_sa_nat_direction(self):
        # Create route policies on both sides with Destination as tunnel
        self.step.genStep("Enable nat and create route policies on both sides with Destination as tunnel.")
        tunnels_alias = ["gms_%s_%s" % (self.sps[0]['name'].upper(), self.sps[1]['name'].upper()),
                         "gms_%s_%s" % (self.sps[1]['name'].upper(), self.sps[0]['name'].upper())]
        for i,spsession in enumerate(self.spsessions):
            spsession.execute("system nat enable")
            deleteRoutePolicies(spsession)
            tunnel_rest = applianceGet(RestURL.TUNNELS, 'no' if i==0 else 'yes')
            tunnel = [x for x in tunnel_rest if tunnel_rest[x]['alias'] == tunnels_alias[i]][0]
            spsession.execute("route-map map1 10 match protocol ip any any")
            spsession.execute("route-map map1 10 set tunnel %s" % tunnel)
        
        # Verify NAT Direction options are "inbound", "outbound" and "none"
        self.step.genStep('Click icon of "Advanced Settings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Verify NAT Direction options are %s.' % self.nat_dir)
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        options = self.page.be.select(section=self.page.tb.select(column=self.els['table nat_direction'])['loc']).options
        assert_equal(sorted(options), sorted(self.nat_dir))
        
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
        
        # Generate icmp traffic
        self.step.genStep("Generate an icmp flow.")
        pinging(self.tgs_info[0], self.tgs_info[1])
        time.sleep(15)
        
        # Verify traffic should be nated - nat direction is "inbound" in flow details
        self.step.genStep("Get spb flow detail from the Rest.")
        detail = self.getFlowDetailRest(col=3, val='Icmp', other_app='yes')['NAT']['NAT']
        self.step.genInfo("Detail: %s." % detail)
        assert_equal(detail['Priority in Map'], self.pri)
        assert_equal(detail['NAT type'], self.src_nat)
        assert_equal(detail['NAT direction'], self.nat_dir[0])
        
        self.step.genStep("Abort icmp traffic.")
        pingAbort(self.tgs_info[0])
        
        # Modify nat policy:
        # NAT Direction: outbound
        self.step.genStep("Modify nat policy: outbound as NAT Direction.")
        summary = "Protocol icmp, Source IP/Subnet " + self.tgs_info[1]['datapath_ip'].strip() + '/' + '32'
        vals[self.page.el['table hdr_match_criteria']] = summary
        vals[self.page.el['table nat_direction']] = self.nat_dir[1]
        self.page.tb.set(row=self.pri, value=vals)
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        
        # Modify route policy by setting pass-through as Destination on both sides
        self.step.genStep("Modify route policy by setting pass-through as Destination on both sides.")
        for spsession in self.spsessions:
            spsession.execute("route-map map1 10 set pass-through shaped")
        
        # Generate icmp traffic again
        self.step.genStep("Generate an icmp flow.")
        self.tgs_info[1]['tgsess'].execute("ping www.google.com > /dev/null &")
        time.sleep(15)
        
        # Verify traffic should be nated - nat type is "source-nat" in flow details
        self.step.genStep("Get spb flow detail from the Rest.")
        detail = self.getFlowDetailRest(col=3, val='Google', other_app='yes')['NAT']['NAT']
        self.step.genInfo("Detail: %s." % detail)
        assert_equal(detail['Priority in Map'], self.pri)
        assert_equal(detail['NAT type'], self.src_nat)
        assert_equal(detail['NAT direction'], self.nat_dir[1])
        
        self.step.genStep("Abort icmp traffic.")
        pingAbort(self.tgs_info[0])
        
        # Modify nat policy:
        # NAT Direction: none
        self.step.genStep("Modify nat policy: none as NAT Direction.")
        vals[self.page.el['table nat_direction']] = self.nat_dir[2]
        self.page.tb.set(row=self.pri, value=vals)
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        
        # Verify NAT Type is changed to "no-nat" automatically
        self.step.genStep('Verify NAT Type is changed to "no-nat" automatically.')
        nat_type = self.page.be.select(section=self.page.tb.select(row=self.pri,column=self.page.el['table nat_type'])['loc']).value
        assert_equal(nat_type, self.no_nat)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            pingAbort(self.tgs_info[0])
            pingAbort(self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            for spsession in self.spsessions:
                deleteRoutePolicies(spsession)
                spsession.close()
            self.page.tb.delete()
            self.page.be.button(ui_name=self.els['button apply']).click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
