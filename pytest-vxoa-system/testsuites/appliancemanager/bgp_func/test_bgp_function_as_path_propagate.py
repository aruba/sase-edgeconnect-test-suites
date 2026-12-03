import pytest
import lab_credentials
from api.common.apmgm_dependency import *
import copy

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_as_path_propagate
]
class TestBgpFunctionAsPathPropagate(unittest.TestCase):
    """
    Verify function as path propagate works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][1])
        assert_true(Login().login())
        
    def test_BgpFunctionAsPathPropagate(self):
        sps_name = ['awa-vx1000a', 'awa-vx2000b', 'awa-vx1000e']
        self.sps = []
        for name in sps_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.vrs_name = ['awa-vr2', 'awa-csr1000v']

        matched_ip = re.match('.*system mode bridge ip (([0-9\.]+)\s*/24)\s*nexthop\s*([0-9\.]*)', self.sps[0]['init_script'], re.S)
        local_ip = matched_ip.group(2)
        remote_ip = matched_ip.group(3)
        
        matched_ip = re.match('.*system mode router ip (([0-9\.]+)\s*/24)\s*nexthop\s*([0-9\.]*)', self.sps[2]['init_script'], re.S)
        local_ipe = matched_ip.group(2)
        remote_ipe = matched_ip.group(3)
        local_ipb = (lab_credentials.get('ip_0688'))
        remote_ipb = (lab_credentials.get('ip_0687'))
        
        self.step.genStep('Enable bgp in appliance "{}" and add bgp peer "{}" with type branch.'.format(sps_name[0],self.vrs_name[0]))
        bgp_sys_a = {
                      "graceful_restart_en": False,
                      "asn": 100,
                      "enable": True,
                      "max_restart_time": 120,
                      "stale_path_time": 150,
                      "redist_ospf": True,
                      "redist_ospf_filter": 0,
                      "rtr_id": local_ip,
                      "remote_as_path_advertise": False
                    }
        appliancePostByIndex(RestURL.BGP_CONFIG, bgp_sys_a, sps_name[0])
        bgp_neighbor_a = {
                          remote_ip: {
                            "as_prepend": 0,
                            "self": remote_ip,
                            "next_hop_self": False,
                            "ka": 30,
                            "enable": True,
                            "med": 0,
                            "in_med": 0,
                            "import_rtes": True,
                            "type": "Branch",
                            "hold": 90,
                            "export_map": 4294967295,
                            "loc_pref": 100,
                            "remote_as": 101,
                            "password": lab_credentials.get('web_password')
                          }
                        }
        appliancePostByIndex(RestURL.BGP_CONFIG_NEIGHBOR, bgp_neighbor_a, sps_name[0])

        self.step.genStep('Enable option "Redistribute BGP routes to Ecorg peers" in appliance "{}".'.format(sps_name[0]))
        routes_config = {"auto_subnet": {"self": True, "add_local_lan": False, "add_local_wan": False, "add_local_metric": 50,
                         "redist_bgp": True, "redist_ospf": False, "redist_ospf_metric": 0, "redist_ospf_filter": 0}}
        appliancePostByIndex(RestURL.SYSTEM, routes_config, sps_name[0])

        self.step.genStep('Add manage routes between appliances "{0}" and appliance "{1}".'.format(sps_name[1], sps_name[2]))
        self.org_cur_routes_b = applianceGetByIndex(RestURL.NETWORK_ROUTES, sps_name[1])
        new_routes_b = copy.deepcopy(self.org_cur_routes_b)
        new_routes_b['mgmt'].append({"prefix": (lab_credentials.get('ip_0691') + "/24"), "nexthop": (lab_credentials.get('ip_0687')), "nexthopId": "1",
                                   "ifname": "wan0", "metric": 1, "source": ("0.0.0.0"), "dynamic": False, "active": True})
        appliancePostByIndex(RestURL.NETWORK_ROUTES, new_routes_b, sps_name[1])
        self.org_cur_routes_e = applianceGetByIndex(RestURL.NETWORK_ROUTES, sps_name[2])
        new_routes_e = copy.deepcopy(self.org_cur_routes_e)
        new_routes_e['mgmt'].append({"prefix": (lab_credentials.get('ip_0686') + "/24"), "nexthop": (lab_credentials.get('ip_0692')), "nexthopId": "0",
                                     "ifname": "wan0", "metric": 1, "source": ("0.0.0.0"), "dynamic": False, "active": True})
        appliancePostByIndex(RestURL.NETWORK_ROUTES, new_routes_e, sps_name[2])


        self.step.genStep('Enable BGP peers between appliances "{0}" and appliance "{1}".'.format(sps_name[1], sps_name[2]))
        bgp_sys_b = {
                      "graceful_restart_en": False,
                      "asn": 105,
                      "enable": True,
                      "max_restart_time": 120,
                      "stale_path_time": 150,
                      "redist_ospf": True,
                      "redist_ospf_filter": 0,
                      "rtr_id": local_ipb,
                      "remote_as_path_advertise": False
                    }
        bgp_sys_e = {
                      "graceful_restart_en": False,
                      "asn": 105,
                      "enable": True,
                      "max_restart_time": 120,
                      "stale_path_time": 150,
                      "redist_ospf": True,
                      "redist_ospf_filter": 0,
                      "rtr_id": local_ipe,
                      "remote_as_path_advertise": False
                    }
        bgp_neighbor_b = {
                          local_ipe: {
                            "as_prepend": 0,
                            "self": local_ipe,
                            "next_hop_self": False,
                            "ka": 30,
                            "enable": True,
                            "med": 0,
                            "in_med": 0,
                            "import_rtes": True,
                            "type": "Branch",
                            "hold": 90,
                            "export_map": 4294967295,
                            "loc_pref": 100,
                            "remote_as": 105,
                            "password": ""
                          }
                        }
        bgp_neighbor_e = {
                          local_ipb: {
                            "as_prepend": 0,
                            "self": local_ipb,
                            "next_hop_self": False,
                            "ka": 30,
                            "enable": True,
                            "med": 0,
                            "in_med": 0,
                            "import_rtes": True,
                            "type": "Branch",
                            "hold": 90,
                            "export_map": 4294967295,
                            "loc_pref": 100,
                            "remote_as": 105,
                            "password": ""
                          }
                        }
        appliancePostByIndex(RestURL.BGP_CONFIG, bgp_sys_b, sps_name[1])
        appliancePostByIndex(RestURL.BGP_CONFIG_NEIGHBOR, bgp_neighbor_b, sps_name[1])
        appliancePostByIndex(RestURL.BGP_CONFIG, bgp_sys_e, sps_name[2])
        appliancePostByIndex(RestURL.BGP_CONFIG_NEIGHBOR, bgp_neighbor_e, sps_name[2])

        self.step.genStep('Wait 60s and verify the routes is redistribute with out as path in appliance "{}".'.format(sps_name[2]))
        time.sleep(150)
        all_subnets = applianceGetByIndex(RestURL.SUBNETS3_ALL, sps_name[2])
        learn_num = 0
        for route in all_subnets['subnets']['entries']:
            if route['state']['adminDistance'] == 200:
                assert_equal(route['state']['aspath'], '')
                learn_num += 1
        assert_true(learn_num >= 10)

        self.step.genStep('Enable option "AS Path Propagate" in appliance "{}".'.format(sps_name[1]))
        cbgp = ConfBgp()
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox def_as_path_propagate']).set(True)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)

        self.step.genStep('Wait 15s and verify as path is correct in routes learned by appliance "{}".'.format(sps_name[2]))
        time.sleep(15)
        all_subnets = applianceGetByIndex(RestURL.SUBNETS3_ALL, sps_name[2])
        learn_num = 0
        for route in all_subnets['subnets']['entries']:
            if route['state']['adminDistance'] == 200 and route['state']['prefix'] != (lab_credentials.get('ip_0541') + '/26'):
                assert_equal(route['state']['aspath'], '101 ,104 ,105 ,106 ')
                learn_num += 1
        assert_true(learn_num >= 10)

    def tearDown(self):
        try:
            self.step.genStep('Restore appliances setting.')
            appliancePostByIndex(RestURL.NETWORK_ROUTES, self.org_cur_routes_e, 'e')
            appliancePostByIndex(RestURL.NETWORK_ROUTES, self.org_cur_routes_b, 'b')
            appliancePostByIndex(RestURL.BGP_CONFIG_NEIGHBOR, {}, 'a')
            appliancePostByIndex(RestURL.BGP_CONFIG_NEIGHBOR, {}, 'b')
            appliancePostByIndex(RestURL.BGP_CONFIG_NEIGHBOR, {}, 'e')
            disable_cfg = {"graceful_restart_en": False, "asn": 1, "enable": False, "max_restart_time": 120,
                           "stale_path_time": 150, "redist_ospf": True, "redist_ospf_filter": 0, "rtr_id": ('0.0.0.0'),
                            "remote_as_path_advertise": False
                           }
            appliancePostByIndex(RestURL.BGP_CONFIG, disable_cfg, 'a')
            appliancePostByIndex(RestURL.BGP_CONFIG, disable_cfg, 'b')
            appliancePostByIndex(RestURL.BGP_CONFIG, disable_cfg, 'e')
            routes_config = {"auto_subnet": {"self": True, "add_local_lan": False, "add_local_wan": False, "add_local_metric": 50,
                         "redist_bgp": False, "redist_ospf": False, "redist_ospf_metric": 0, "redist_ospf_filter": 0}}
            appliancePostByIndex(RestURL.SYSTEM, routes_config, 'a')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
