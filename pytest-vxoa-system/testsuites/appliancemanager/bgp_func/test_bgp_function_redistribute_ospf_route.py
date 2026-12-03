import lab_credentials
import pytest
from api.common.apmgm_dependency import *
import copy

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_redistribute_ospf_route
]
class TestBgpRedistributeOspfRoute(unittest.TestCase):
    """
    VXOA:Verify function "Redistribute OSPF Routes to BGP" works well.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        self.peer_app = self.drive_data['test_apps'][0]
        test_app_obj = ApMgmGlobals.getApplianceByIndex(self.test_app)
        self.peer_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.peer_app))
        self.app_ses = ApplianceSession(test_app_obj)
        assert_true(Login(test_app_obj).login())
        
    def test_bgp_redistribute_ospf_route(self):
        self.step.genStep('Enable OSPF function in test appliance.')
        ospf_config = applianceGetByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.test_app)
        self.org_ospf_config = copy.copy(ospf_config)
        ospf_config['enable'] = 'true'
        ospf_config['routerId'] = (lab_credentials.get('ip_0680'))
        appliancePostByIndex(RestURL.OSPF_CONFIG_SYSTEM, ospf_config, self.test_app)
        interface_config = {
                                    "lan0": {
                                    "cost": 1,
                                    "area": (lab_credentials.get('ip_0001')),
                                    "authKey": "",
                                    "md5Password": "",
                                    "authType": "None",
                                    "comment": "",
                                    "priority": 1,
                                    "transmitDelay": 1,
                                    "retransmitInterval": 4,
                                    "helloInterval": 10,
                                    "deadInterval": 40,
                                    "md5Key": 0,
                                    "adminStatus": 'true'
                                  }
                            }
        appliancePostByIndex(RestURL.OSPF_CONFIG_INTF, interface_config, self.test_app)

        self.step.genStep('Add routes in appliances A and B to make sure the BGP can be established.')
        route_cmd_a = ('ip route {0} {1} bvi0 1 0.0.0.0').format(self.drive_data['vb_wan_sub'][0], self.drive_data['va_nh'][0])
        self.peer_ses.execute(route_cmd_a)
        route_cmd_b = ('ip route {0} {1} wan0 1 0.0.0.0').format(self.drive_data['va_lan_sub'][0], self.drive_data['vb_wan_nh'][0])
        self.app_ses.execute(route_cmd_b)
        
        self.step.genStep('Enable BGP function and add a bgp peer(appliance A) in appliance B.')
        bgp_cmd_b = ['bgp asn 102', 'bgp neighbor {} remote-as 100 branch'.format(self.drive_data['va_lan_ip'][0]), 'bgp router-id {}'.format(self.drive_data['vb_wan_ip'][0]), 'bgp enable']
        for cmd in bgp_cmd_b:
            self.app_ses.execute(cmd)
        
        self.step.genStep('Enable BGP function and add a bgp peer(appliance B) in appliance A.')
        bgp_cmd_a = ['bgp asn 100', 'bgp neighbor {} remote-as 102 branch'.format(self.drive_data['vb_wan_ip'][0]), 'bgp router-id {}'.format(self.drive_data['va_lan_ip'][0]), 'bgp enable']
        for cmd in bgp_cmd_a:
            self.peer_ses.execute(cmd)

        self.step.genStep('Enable function of "Redistribute OSPF Routes to BGP" and set correct filter tag.')
        cbgp = ConfBgp()
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox def_rortb']).set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_filter_tag']).set(4294967295)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)

        self.step.genStep('Verify the setting are applied successful through checking rest url.')
        rest_data = applianceGetByIndex(RestURL.BGP_CONFIG, self.test_app)
        assert_true(rest_data['redist_ospf'])
        assert_equal(rest_data['redist_ospf_filter'], 4294967295)

        self.step.genStep('Verify some OSPF routes are learned in peer bgp.')
        time.sleep(90)
        total_routes = applianceGetByIndex(RestURL.SUBNETS3_ALL, self.peer_app)['subnets']['count']
        assert_true(total_routes > 11)

        self.step.genStep('Disable function of "Redistribute OSPF Routes to BGP" and restore filter tag to 0.')
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_filter_tag']).set(0)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox def_rortb']).set(False)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)

        self.step.genStep('Verify the setting are applied successful through checking rest url.')
        rest_data = applianceGetByIndex(RestURL.BGP_CONFIG, self.test_app)
        assert_false(rest_data['redist_ospf'])
        assert_equal(rest_data['redist_ospf_filter'], 0)

        self.step.genStep('Verify some OSPF routes are learned in peer bgp.')
        total_routes = applianceGetByIndex(RestURL.SUBNETS3_ALL, self.peer_app)['subnets']['count']
        assert_true(3 <= total_routes <= 5)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable BGP in test appliances.')
            self.peer_ses.execute("no bgp neighbor %s" % self.drive_data['vb_wan_ip'][0])
            self.peer_ses.execute("bgp disable")
            self.app_ses.execute("no bgp neighbor %s" % self.drive_data['va_lan_ip'][0])
            self.app_ses.execute("bgp disable")
            self.app_ses.close()
            appliancePostByIndex(RestURL.OSPF_CONFIG_INTF, {}, self.test_app)
            appliancePostByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.org_ospf_config, self.test_app)
            Sel().quit()
