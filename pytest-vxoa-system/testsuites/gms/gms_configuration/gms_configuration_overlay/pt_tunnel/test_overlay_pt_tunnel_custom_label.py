import lab_credentials
import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_pt_tunnel_custom_label
]
class TestOverlayPtTunnelCustomLabel(unittest.TestCase):
    """
    GMS-12205:Passthrough tunnels on configured custom wan labels.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tgs = createAllTgInfos()
        self.gmsrest = GmsRest()
        self.org_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def test_overlay_pt_tunnel_custom_label(self):
        self.step.genStep("Add a new interface label ADSL.")
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, {"lan":{"4":{"name":"Voice","active":True},"5":{"name":"Data","active":True}},"wan":{"1":{"name":"MPLS","active":True},"2":{"name":"Internet","active":True},"3":{"name":"LTE","active":True},"6":{"name":"ADSL","active":True}}})
        
        self.step.genStep("Set wan0 interfaces of two appliance to ADSL.")
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        new_label = 'ADSL'
        self.lan_labels = self.drive_data['lan_label']
        self.wan_labels = self.drive_data['wan_label']
        self.wan_labels.insert(3, new_label)
        cur_setting = applianceGet(RestURL.DEPLOYMENT)
        self.org_setting = copy.deepcopy(cur_setting)
        cur_setting = self.gmsrest.changeInterfaceLabel(cur_setting, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[3]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting['sysConfig'], 'modeIfs':cur_setting['modeIfs'], 'dpRoutes':cur_setting['dpRoutes']})
        cur_setting_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        self.org_setting_b = copy.deepcopy(cur_setting_b)
        cur_setting_b = self.gmsrest.changeInterfaceLabel(cur_setting_b, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[3]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting_b['sysConfig'], 'modeIfs':cur_setting_b['modeIfs'], 'dpRoutes':cur_setting_b['dpRoutes']}, other_app = 'yes')
        
        self.step.genStep("Set the internal subnets.")
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[(lab_credentials.get('ip_0012') + "/24")]})
        
        ol = 'pt-ol-12205'
        self.step.genStep("Add a new overlay {0}:\n\
                            Match Traffic: {1}\n\
                            Wan ports: {2}\n\
                            Internet Traffic: Break Out Locally(Primary:{3})-->Drop."
                            .format(ol, self.lan_labels[1], self.wan_labels[0], self.wan_labels[3]))
        self.step.genStep("Add a new overlay '%s' with traffic access policy(lan port) set as '%s' and apply it to appliances." % (ol, self.lan_labels[1]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[3]]],"backup": []},
                "internetPolicy":{"policyList":["local_breakout"],"localBreakout":{"primary":[wan_labels[self.wan_labels[3]]],"backup":[]}}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep('Verify passthrough tunnels for policy "Break Out Locally is created.')
        menu = Menu()
        tun_tab = TunnelsTab()
        menu.open(tun_tab.menu_nav[0], tun_tab.menu_nav[1])
        time.sleep(10)
        tun_tab.be.button(ui_name=tun_tab.el['button def_passthrough']).click()
        tb_dt = tun_tab.tb.data()
        pt_tun_name = 'Passthrough_' + new_label + '_' + ol
        ps_name = 'Overlay_' + ol + '_Primary'
        for dt in tb_dt:
            if dt[2] == pt_tun_name:
                assert_equal(ps_name, dt[9])
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ["9090"], protocol='tcp')
        
        self.step.genStep("Verify this flow is passthrough from this tunnel.")
        mft = FlowsTab()
        menu.open(mft.menu_nav[0],mft.menu_nav[1])
        time.sleep(10)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(5)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[7] == '9090':
                assert_true(pt_tun_name in dt[11])
                assert_true(pt_tun_name in dt[12])
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("Restore every setting about overlay.")
            self.gmsrest.removeApplyOverlay()
            time.sleep(10)
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[]})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting['sysConfig'], 'modeIfs':self.org_setting['modeIfs'], 'dpRoutes':self.org_setting['dpRoutes']})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting_b['sysConfig'], 'modeIfs':self.org_setting_b['modeIfs'], 'dpRoutes':self.org_setting_b['dpRoutes']}, other_app = 'yes')
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.org_labels)
            Sel().quit()
        
        
