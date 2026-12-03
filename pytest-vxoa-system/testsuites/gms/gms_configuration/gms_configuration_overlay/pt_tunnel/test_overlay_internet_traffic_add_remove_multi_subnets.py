import lab_credentials
import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_internet_traffic_add_remove_multi_subnets
]
class TestOverlayInternetTrafficAddRemoveMultiSubnets(unittest.TestCase):
    """
    GMS-12283:add multiple subnets as internal subnets and traffic not destined to these subnets should be considered as internet traffic.
    GMS-12239:remove multiple subnets and save internal subnets tab.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def test_overlay_internet_traffic_add_remove_multi_subnets(self):
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.drive_data['lan_label']
        self.wan_labels = self.drive_data['wan_label']
        cur_setting = applianceGet(RestURL.DEPLOYMENT)
        self.org_setting = copy.deepcopy(cur_setting)
        self.step.genStep("Set wan0 interfaces of two appliance to {} and lan0 to {}.".format(self.wan_labels[0], self.lan_labels[1]))
        cur_setting = self.gmsrest.changeInterfaceLabel(cur_setting, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting['sysConfig'], 'modeIfs':cur_setting['modeIfs'], 'dpRoutes':cur_setting['dpRoutes']})
        cur_setting_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        self.org_setting_b = copy.deepcopy(cur_setting_b)
        cur_setting_b = self.gmsrest.changeInterfaceLabel(cur_setting_b, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting_b['sysConfig'], 'modeIfs':cur_setting_b['modeIfs'], 'dpRoutes':cur_setting_b['dpRoutes']}, other_app = 'yes')
        
        self.step.genStep("Enable appliances local subnets.")
        list(map(lambda x: configLocalSubnetsSharing(x), self.spsessions))
        
        ol = 'pt-ol-12283'
        self.step.genStep("Add a new overlay {0}:\nMatch Traffic: {1}\nWan ports: {2}\nInternet Traffic: Drop.".format(ol, self.lan_labels[1], self.wan_labels[0]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":[]}
                }
        self.ol_id = self.gmsrest.addOverlay(data)     
        
        self.step.genStep("Add multiple subnets as internal subnets.")
        menu = Menu()
        biot = BusinessIntentOverlaysTab()
        menu.open(biot.menu_nav[0], biot.menu_nav[1])
        time.sleep(10)
        biot.be.icon(attr=biot.el['icon internet_traffic'], section=biot.el['text def_internet_traffic']).click(5)
        btn_add = biot.be.button(ui_name=biot.el['button add'], section=biot.el['text internal_subnets'])
        btn_add.click(0.5)
        biot.tb.set(1, [(lab_credentials.get('ip_0008') + '/8')])
        btn_add.click(0.5)
        biot.tb.set(1, [(lab_credentials.get('ip_2421') + '/16')])
        btn_add.click(0.5)
        biot.tb.set(1, [(lab_credentials.get('ip_3034') + '/24')])
        
        self.step.genStep("Click button save and verify message of saving successfully is popped out.")
        biot.be.button(ui_name=biot.el['button save']).click(1)
        assert_true(biot.be.text(ui_name=biot.el['text saved_msg']).is_displayed())
        
        self.step.genStep("Apply the overlay.")
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ["9090"], protocol='tcp')
        
        self.step.genStep("Verify this flow is dropped for setting of internal subnets.")
        mft = FlowsTab()
        menu.open(mft.menu_nav[0],mft.menu_nav[1])
        time.sleep(5)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[7] == '9090':
                assert_equal('Policy drop', dt[11])
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
                
        self.step.genStep('Remove the multiple subnets.')
        menu.open(biot.menu_nav[0], biot.menu_nav[1])
        time.sleep(15)
        biot.be.icon(attr=biot.el['icon internet_traffic'], section=biot.el['text def_internet_traffic']).click(5)
        biot.tb.delete()
        
        self.step.genStep("Click button save and verify message of saving successfully is popped out.")
        biot.be.button(ui_name=biot.el['button save']).click(2)
        assert_true(biot.be.text(ui_name=biot.el['text saved_msg']).is_displayed())
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ["9090"], protocol='tcp')
        
        self.step.genStep("Verify this flow is passed through overlay tunnel.")
        TabNav().switch(mft.el['text tab_name'])
        time.sleep(8)
        tb_dt = mft.tb.data()
        apps_dt = []
        for dt in tb_dt:
            if dt[7] == '9090':
                apps_dt.append([dt[0], dt[11], dt[12]])
        assert_equal('to_' + apps_dt[0][0] + '_' + ol, apps_dt[1][1])
        assert_equal('to_' + apps_dt[1][0] + '_' + ol, apps_dt[0][1])
        for dt in apps_dt:
            assert_equal(dt[1], dt[2])
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("Restore every setting about overlay.")
            [lambda x: configLocalSubnetsSharing(x, 'disable') for x in self.spsessions]
            self.gmsrest.removeApplyOverlay()
            time.sleep(10)
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[]})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting['sysConfig'], 'modeIfs':self.org_setting['modeIfs'], 'dpRoutes':self.org_setting['dpRoutes']})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting_b['sysConfig'], 'modeIfs':self.org_setting_b['modeIfs'], 'dpRoutes':self.org_setting_b['dpRoutes']}, other_app = 'yes')
            Sel().quit()
        
        
