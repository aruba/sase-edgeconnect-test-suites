import lab_credentials
import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms_configuration_overlays_advanced,
    pytest.mark.test_aa_overlays_advanced_setup
]
class TestOverlaysAdvancedSetup(unittest.TestCase):
    """
    Setup environment for overlays
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        
    def test_OverlaysAdvancedSetup(self):
        
        self.step.genStep('Get appliance current version')
        ApMgmGlobals.getApVer()
        self.step.genStep('Remove existent overlays')
        gmsrest = GmsRest()
        gmsrest.removeApplyOverlay()
        gmsrest.delOverlays()
        self.step.genStep('Remove existent tunnel groups')
        gmsrest.removeApplyTunnelGroups()
        gmsrest.delTunnelGroups()
        self.step.genStep('Turn off gms tunnel group manager')
        postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, {"enable":False})
        self.step.genStep('Turn on gms overlay manager')
        overlay_mana_set_data = {
                                  "enable": True,
                                  "autoReclassifyValues": 0,
                                  "resetAllFlows": False,
                                  "tunnelMode": "",
                                  "ipsecPresharedKey": "",
                                  "pollingInterval": 60,
                                  "settings": {}
                                }
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_mana_set_data)
        
        self.step.genStep('Configure Interface labels')
        lb_json = {"wan":{"1":{"name": "MPLS","active":True},
                          "2":{"name":"Comcast","active":True},
                          "3":{"name":"LTE","active":True},
                          "4":{"name":"ATT","active":True}},
                   "lan":{"5":{"name": "Voice","active":True},
                          "6":{"name":"Data","active":True}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, lb_json)
        self.step.genStep('Push Interface labels')
        gmsrest.pushLabels()
        
        self.step.genStep('Add routes for appliances')
        spa_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex('A'))
        spa_ses.execute('system auto-subnet disable')
        spa_ses.execute('write memory')
        applianceCliToShell(spa_ses)
        spa_ses.execute(('ip route del default via ' + lab_credentials.get('ip_1029')))
        spa_ses.execute(('ip route add default via ' + lab_credentials.get('ip_1029') + ' dev bvi0 onlink'))
        spa_ses.close()
        spb_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex('B'))
        spb_ses.execute('system auto-subnet disable')
        spb_ses.execute('no ip default-gateway')
        spb_ses.execute(('ip default-gateway ' + lab_credentials.get('ip_1034') + ' wan0'))
        spb_ses.execute('write memory')
        spb_ses.close()
        spc_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex('C'))
        spc_ses.execute('system auto-subnet disable')
        spc_ses.execute('no ip default-gateway')
        spc_ses.execute(('ip default-gateway ' + lab_credentials.get('ip_1039') + ' wan0'))
        spc_ses.execute('write memory')
        spc_ses.close()
        spd_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex('D'))
        spd_ses.execute('system auto-subnet disable')
        spd_ses.execute('no ip default-gateway')
        spd_ses.execute(('ip default-gateway ' + lab_credentials.get('ip_1045') + ' wan0'))
        spd_ses.execute('write memory')
        spd_ses.close()
        
    def tearDown(self):
        Sel().quit()
