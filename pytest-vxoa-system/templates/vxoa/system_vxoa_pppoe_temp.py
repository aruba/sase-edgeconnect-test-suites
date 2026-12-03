import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

import re

class SystemVxoaPppoeTemp(object):

    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # TG
        self.tgs = createSpecificTgInfos(["tga", "tgb1", "tgb2"], params_match_rule='full')
        # ECV
        self.sp_name = self.drive_data['sp2']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        # VRs
        self.vrs_name = ['autop-rtrB1']
        self.vrs = createSpecificVRInfo(self.vrs_name)

        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']

        # DHCP Settings
        self.dhcpserver = self.drive_data['dhcpserver'][0]
        self.dhcp_option = False
        self.dhcp_option_type = "append"
        # self.dhcprelay = self.spsessions #device vxb session
        self.dhcprelay = self.sps[0]
        self.dhcp_interface = 0  # for lan0

        # PPPoE settings
        self.step.genStep("Setup Config PPPoE ")
        self.pool_address = self.drive_data['pool_address'][0]
        self.pppoe_id = self.drive_data['pppoe_id'][0]
        self.pppoe_name = self.drive_data['ppp_name'][0]
        self.pppoe_if = self.drive_data['pppoe_if'][0]
        self.pppoe_rtr = 'rtr5'
        self.pppoe_user = self.drive_data['pppoe_user'][0]
        self.pppoe_pwd = self.drive_data['pppoe_pwd'][0]
        self.pppoe_auth = self.drive_data['pppoe_auth'][0]
        self.new_user = self.drive_data['new_credential'][0]
        self.new_pwd = self.drive_data['new_credential'][1]
        self.exp_msg = "% Shutdown of " + self.pppoe_name + " Point-to-Point interface is not allowed"

        # NEW DHCP
        self.interfaceName = ["eth1", "eth2"]
        self.dhcpclient = self.tgs[1]
        #self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf=self.interfaceName[0])

        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan0]
        ]

    def config_pppoe_via_cli(self,config=True,name=""):
        if not name:
            name = self.pppoe_name
        ppp_number = re.split(r'\D+', name)
        cmd_x = 'interface %s virtual pppoe' % name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        if config:
            self.step.genStep("Config PPPoE on %s on %s" % (self.pppoe_if, self.sp_name[0]))
            self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
            time.sleep(10)
            result = self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
            time.sleep(10)
            if int(ppp_number[1]) >= 10:
                log_msg = """% Invalid interface name ppp"""+ppp_number[1]+""". Supported interface names are ppp0 to ppp9.\r
% An internal error occurred."""
                assert_true(log_msg in result)
        else:
            self.step.genStep("Un-Config PPPoE on %s on %s" % (self.pppoe_if, self.sp_name[0]))
            result = self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
            time.sleep(10)
            if int(ppp_number[1]) >= 10:
                log_msg = """% virtual pppoe interface ppp"""+ppp_number[1]+""" does not exist."""
                assert_true(log_msg in result)

    def config_pppoe_via_gms(self,config=True,name=""):
        result = {}
        if not name:
            name = self.pppoe_name
        ppp_number = re.split(r'\D+', name)
        if config:
            self.step.genStep("Create PPP interface on the appliance via GMS ")
            ppp_config = {
                name: {
                    "DNS2": "0.0.0.0",
                    "DNS1": "0.0.0.0",
                    "DEFAULTROUTE": False,
                    "PING": 0,
                    "CLAMPMSS": 1412,
                    "DEMAND": False,
                    "CONNECT_POLL": 2,
                    "UNIT": int(ppp_number[1]),
                    "ACNAME": "",
                    "PPPOE_TIMEOUT": 80,
                    "LINUX_PLUGIN": "/etc/ppp/plugins/rp-pppoe.so",
                    "ETH": self.pppoe_if,
                    "PASSWORD": self.pppoe_pwd,
                    "CONNECT_TIMEOUT": 30,
                    "DNSTYPE": "NOCHANGE",
                    "RETRY_ON_FAILURE": True,
                    "FIREWALL": 0,
                    "PPPD_EXTRA": "",
                    "PEERDNS": False,
                    "PPPOE_EXTRA": "",
                    "SERVICENAME": "",
                    "SYNCHRONOUS": False,
                    "USERNAME": self.pppoe_user,
                    "self": name,
                    "LCP-INTERVAL": 20,
                    "LCP-FAILURE": 3
                }
            }
            result = postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % self.b_ne, ppp_config)
            time.sleep(30)
            if int(ppp_number[1]) >= 10:
                assert_true("200" and "Set successful." not in result.values())
        else:
            self.step.genStep("Unconfig/Delete PPP interface on the appliance via GMS ")
            result = deleteGmsRestSession(GmsRestURL.APPLIANCE_PPPOE_DEL % (self.b_ne , name))
            time.sleep(30)

    def get_deployment_data(self):
        self.step.genStep("Get appliance deployment APIs ")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.json_data_with_wan0 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        self.deployment_before = copy.deepcopy(self.json_data_with_wan0)
        self.step.genInfo(self.json_data_with_wan0)
                
    def update_deployment_with_pppoe(self):
        #self.get_deployment_data()
        self.step.genStep("Configure PPP0 interface  in deploy page")
        for i in self.json_data_with_wan0["modeIfs"]:
            if i["ifName"] == self.pppoe_if:
                i["ifName"] = self.pppoe_name
                logger.info(i["applianceIPs"][0]["ip"])
                for j in i["applianceIPs"]:
                    j["ip"] = ""
                    j["wanNexthop"] = ""
                    j["mask"] = ""
                    j["dhcp"] = True
        validate = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, self.json_data_with_wan0)
        self.step.genInfo("%s" % validate)

    def restore_deployment(self):
        self.step.genStep("restore wan0 interface  in deploy page")
        validate = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, self.deployment_before)
        self.step.genInfo("%s" % validate)

    def verifyPPPoE_virtual(self, exp_state='UP', exp_cnt=1):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 5):
            output = self.spsessions[0].execute('show interfaces virtual', timeout=180)
            state_cnt = output.count(exp_state)
            self.step.genInfo("Loop: %d, State: %s, Count/Expected: %d/%d" % (num + 1, exp_state, state_cnt, exp_cnt))
            if state_cnt == exp_cnt:
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
        self.step.genStep("Verify PPPoE interface IPs: %s" % ips)
        assert_equal(len(ips), exp_cnt)

    def verifyPPPoE_interface(self):
        ret2 = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name)
        pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret2, re.M)[0]
        self.step.genStep("Verify PPPoE inteface %s has ip address: %s" % (self.pppoe_name, pppoe_ip))
        assert_true(pppoe_ip != '')

    def uncofig_VR(self):
        self.step.genStep('Restore settings by removing ip pool on VR')
        self.vrs[0]['vr_sess'].execute("conf t")
        self.vrs[0]['vr_sess'].execute("no ip local pool %s" % self.pppoe_config[0][5])
        #self.vrs[0]['vr_sess'].execute("%s " % self.pool_before)

    def pppoe_int_shutdown(self,name=""):
        if not name:
            name = self.pppoe_name
        cmd_x = 'interface %s shutdown' % name
        self.step.genStep("Shutdown  PPPoE interface %s " % name)
        result = self.spsessions[0].execute('%s' % cmd_x, timeout=90)
        time.sleep(10)
        err_msg = """% Shutdown of """+name+""" Point-to-Point interface is not allowed"""
        assert_true(err_msg in result)

    def verify_ppp_in_intf_page(self,config=True,name=""):
        if not name:
            name = self.pppoe_name
        self.intf_page = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % self.b_ne)
        for interface in self.intf_page['ifInfo']:
            if config:
                if interface["ifname"] == name :
                    assert_true(interface["admin"])
                    assert_true(interface["oper"])
            else:
                assert_true(name not in interface["ifname"])

    def verify_ppp_in_route_page(self, config=True, name=""):
        if not name:
            name = self.pppoe_name
        self.route_page = applianceGetBySp(RestURL.NETWORK_ROUTES ,self.sps[0])
        for interface in self.route_page["mgmt"]:
            if config:
                if interface["ifname"] == name:
                    assert_true(interface["dynamic"])
                    assert_true(interface["active"])
            else:
                assert_true(name not in interface["ifname"])

    def verify_ppp_deploy_page(self, config=True, name=""):
        if not name:
            name = self.pppoe_name
        self.dep_page = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        for interface in self.dep_page["modeIfs"]:
            if interface["ifName"] == name:
                if config:
                    assert_true(interface["applianceIPs"][0]["ip"] != "0.0.0.0")
                else:
                    assert_true(interface["applianceIPs"][0]["ip"] == "0.0.0.0")

    def verify_ppp_on_mgmt_services(self, config=True,name=""):
        ret = {}
        if not name:
            name = self.pppoe_name
        mgmt_json_data = applianceGet(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        for service in mgmt_json_data:
            if config:
                if service == "node" or service == "sshd":
                    continue
                else:
                    mgmt_json_data[service]["srcinf"] = name
            else:
                mgmt_json_data[service]["srcinf"] = "any"
        ret = appliancePost(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])
        time.sleep(10)
        assert_true("200" and "Set successful." in ret.values())

    def __verifyPPPoE_intf_status(self, app_sess, exp_state='UP', exp_cnt=1):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        self.step.genInfo("============================================================")
        ips = []
        for num in range(0, 5):
            output = app_sess.execute('show interfaces virtual', timeout=60)
            state_cnt = output.count(exp_state)
            self.step.genInfo("Loop: %d, State: %s, Count/Expected: %d/%d" % (num + 1, exp_state, state_cnt, exp_cnt))
            if state_cnt == exp_cnt:
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
        self.step.genStep("Verify PPPoE interface IPs: %s" % ips)
        assert_equal(len(ips), exp_cnt)

    def __verify_intf_ip(self, app_sess, pp_id, exp_ip):
        ret = app_sess.execute('sh interfaces %s' % pp_id)
        ret_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret, re.M)[0]
        self.step.genStep("PPPoE interface %s has ip address: %s expected is %s" % (pp_id, ret_ip, exp_ip))
        assert_true(ret_ip != '')
        assert_equal(ret_ip, exp_ip)

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("=========================================")
            self.uncofig_VR()
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            self.restore_deployment()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
