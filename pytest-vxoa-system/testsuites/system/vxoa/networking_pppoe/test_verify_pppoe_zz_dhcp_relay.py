import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gms_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_dhcp_relay_vrf_temp import SystemVxoaDhcpRelayVrfTemp
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.test_verifyPPPoEDHCPRelay
]
class test_verifyPPPoEDHCPRelay(SystemVxoaDhcpRelayVrfTemp, TestCase):
    """
    VXOA-61479    TE-841 CFD Automation VXOA-58064 dhcp relay feature on pppoe interface
    author: Pavan

    Testcases:
    1.Verify DHCP relay fucntionality on PPP interface - VXOA-58064
    2.Vefify DHCP relay process is up and running when the wan interface is shutdown - VXOA-60892
    3.Verify DHCP relay process is up and running When the ppp session is down (due to wrong ppp credentials) -VXOA-60892
    4.Verify PPP interface can't be shutdown

    Steps:
    1. Configure PPPoE on wan0 interface.
    2. Configure PPPoE server on cisco VR device and PPPoE client on SP wan interface
    3. Check if the PPPoE interface up and Session is established
    4. Configure DHCP relay on the appliance i.e on lan interface
    5. Set wanem as DHCP server and tgb1 as DHCP Client
    6. Configure mgmt route for self gen traffic
    7. Verify in  appliance shell prompt for DHCP relay process
    8. Verify the DHCP client has acquired the IP
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        #TG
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
        #self.dhcprelay = self.spsessions #device vxb session
        self.dhcprelay = self.sps[0]
        self.dhcp_interface = 0 #for lan0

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
        self.exp_msg = "% Shutdown of "+self.pppoe_name+" Point-to-Point interface is not allowed"

        # NEW DHCP
        self.interfaceName = ["eth1", "eth2"]
        self.dhcpclient = self.tgs[1]
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf=self.interfaceName[0])

        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan0]
        ]
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))

    def test_verifyPPPoEDHCPRelay(self):

        self.step.genStep("Get appliance deployment APIs ")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        json_data_with_wan0 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        self.step.genInfo(json_data_with_wan0)

        """ Scenario 1: Verify DHCP relay functionality on PPPoE interface """
        self.step.genStep("Scenario 1:  Configure DHCP relay on PPoE interface and veirfy if the client "
                          "got the IP address ")

        self.step.genStep("Create PPP0 interface on the appliance via GMS ")
        ppp_config = {
                    "ppp0": {
                    "DNS2": ("0.0.0.0"),
                    "DNS1": ("0.0.0.0"),
                    "DEFAULTROUTE": False,
                    "PING": 0,
                    "CLAMPMSS": 1412,
                    "DEMAND": False,
                    "CONNECT_POLL": 2,
                    "UNIT": 0,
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
                    "self": self.pppoe_name,
                    "LCP-INTERVAL": 20,
                    "LCP-FAILURE": 3
                  }
                }
        postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % b_ne, ppp_config)
        time.sleep(60)

        self.step.genStep("Configure PPP0 interface  in deploy page")
        for i in json_data_with_wan0["modeIfs"]:
            if i["ifName"] == self.pppoe_if:
                i["ifName"] = self.pppoe_name
                logger.info(i["applianceIPs"][0]["ip"])
                for j in i["applianceIPs"]:
                    j["ip"] = ""
                    j["wanNexthop"] = ""
                    j["mask"] = ""
                    j["dhcp"] = True
        validate = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, json_data_with_wan0)
        self.step.genInfo("%s" % validate)

        self.step.genStep("Config PPPoE on VR %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)
        time.sleep(60)
        self.vrs[0]['vr_sess'].execute("conf t")
        self.pool_before = self.vrs[0]['vr_sess'].execute("do show run | include  ip local pool")
        self.vrs[0]['vr_sess'].execute("no ip local pool %s" % self.pppoe_config[0][5])
        self.vrs[0]['vr_sess'].execute("ip local pool pool1 %s " % self.pool_address)
        self.vrs[0]['vr_sess'].execute("do clear ppp all ")
        time.sleep(60)
        self.ret_3 = self.vrs[0]['vr_sess'].execute("do show ip local pool")
        self.step.genStep("show ppp local pool : %s" % self.ret_3)
        self.ret_4 = self.vrs[0]['vr_sess'].execute("do show  ppp all ")
        self.step.genStep("show ppp all output : %s" % self.ret_3)

        self.step.genStep("Verify PPP interface")
        self.__verifyPPPoE()
        self.ppp_before = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name)
        pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', self.ppp_before, re.M)[0]
        self.step.genStep("Verify PPPoE %s ip address: %s" % (self.pppoe_name, pppoe_ip))
        assert_true(pppoe_ip != '')

        self.step.genStep("Setup  DHCP relay on Lan0  interface  in deploy page")
        deploy_JSON_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        self.setupDHCPRelay(deploy_JSON_data, self.dhcp_interface, self.dhcpserver, self.dhcp_option_type,
                            self.dhcprelay, self.dhcp_option)

        self.step.genStep("Create route for self gen traffic")
        json_data_route = {
            "mgmt": [
                {
                    "prefix": self.drive_data['ppp_route'][0],
                    "nexthop": self.drive_data['ppp_route'][2],
                    "ifname": self.drive_data['ppp_route'][3],
                    "dynamic": False,
                    "active": False
                }
            ]
        }
        ret = appliancePostBySp(RestURL.NETWORK_ROUTES, json_data_route, self.sps[0])
        time.sleep(30)

        self.step.genStep("Verify DHCP client  has got the IP address from the server via Relay")
        self.client_mac = self.getTgMacAddress(tg=self.dhcpclient, intf=self.interfaceName[0])
        clients = self.verifyRelayFunctionalityOnClient(interfaceName="eth1", client_mac=self.client_mac)
        self.step.genStep("Following ip are assigned from the server pool")
        self.step.genInfo(clients)

        """ Scenario 2: # verify that even after WAN0 interface is shut down, dhcp relay services are up and running 
        on the appliance 
        """
        self.step.genStep("Scenario 2: Admin down wan0 and check for dhcp services on device ")

        self.spsessions[0].execute('sh interfaces %s' % self.pppoe_if)
        self.spsessions[0].execute('interface %s shutdown' % self.pppoe_if)
        time.sleep(5)
        self.int_status = self.spsessions[0].execute('sh interfaces %s'% self.pppoe_if)
        self.step.genInfo("Interface admin status is %s" % self.int_status)
        self.admin_status = re.search(r"Admin up:\s + (\w+)", self.int_status)
        assert_equal(self.admin_status.group(1), 'no')
        self.virtual_intf_status = self.spsessions[0].execute('sh interfaces virtual')
        self.virt_status = re.search(r"state:\s+(\w+)", self.virtual_intf_status)
        assert_equal(self.virt_status.group(1), 'DOWN')

        self.step.genStep('---Verify there dhcp relay services are still running---')
        applianceCliToShell(self.spsessions[0])
        self.dhcr_status = self.spsessions[0].execute("ps -aux | grep dhcr")
        self.dhcr_output = re.search(r"(\/\w+\/\w+\/(\w+))", self.dhcr_status)
        assert_equal(self.dhcr_output.group(2), 'dhcrelay')
        applianceShellToCli(self.spsessions[0])

        self.spsessions[0].execute('no interface %s shutdown' % self.pppoe_if)
        time.sleep(60)
        self.int_status = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_if)
        self.admin_status = re.search(r"Admin up:\s + (\w+)", self.int_status)
        assert_equal(self.admin_status.group(1), 'yes')

        """Scenario 3: # verify that even after PPP0 interface is shut down, dhcp relay services are up and 
        running on the appliance """
        self.step.genStep("Scenario 3: Change username password on server and make the PPP0 interface down")

        for i in ppp_config:
            ppp_config[self.pppoe_name]["PASSWORD"] = self.new_pwd
            ppp_config[self.pppoe_name]["USERNAME"] = self.new_user

        postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % b_ne, ppp_config)
        time.sleep(60)

        self.step.genStep('Verify PPP interface is down')
        self.spsessions[0].execute('sh interfaces virtual')
        self.virtual_intf_status = self.spsessions[0].execute('sh interfaces virtual')
        self.virt_status = re.search(r"state:\s+(\w+)", self.virtual_intf_status)
        assert_equal(self.virt_status.group(1), 'DOWN')

        self.step.genStep('---Verify there dhcp relay services are still running after ppp itnerface went down---')
        applianceCliToShell(self.spsessions[0])
        self.dhcr_status = self.spsessions[0].execute("ps -aux | grep dhcr")
        self.dhcr_output = re.search(r"(\/\w+\/\w+\/(\w+))", self.dhcr_status)
        assert_equal(self.dhcr_output.group(2), 'dhcrelay')
        applianceShellToCli(self.spsessions[0])

        self.step.genStep('Restore ppp with correct credentials')
        for i in ppp_config:
            ppp_config[self.pppoe_name]["USERNAME"] = self.pppoe_user
            ppp_config[self.pppoe_name]["PASSWORD"] = self.pppoe_pwd
        postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % b_ne, ppp_config)
        time.sleep(90)

        self.__verifyPPPoE()
        self.ppp_after = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name)
        pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', self.ppp_after, re.M)[0]
        self.step.genStep("Verify PPPoE %s ip address: %s" % (self.pppoe_name, pppoe_ip))
        assert_true(pppoe_ip != '')

        """Scenario 4: verify that shutting down of virtual ppp interface is not allowed on appliance cli """
        self.step.genStep("Scenario 4: Shut down virtual ppp interface ")

        self.spsessions[0].execute('sh interfaces virtual')
        time.sleep(10)
        self.ppp_shut_result = self.spsessions[0].execute('interface '+self.pppoe_name+' shutdown')
        time.sleep(10)
        assert_equal(self.exp_msg, self.ppp_shut_result)

    def __verifyPPPoE(self, exp_state='UP', exp_cnt=1):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 5):
            output = self.spsessions[0].execute('show interfaces virtual', timeout=60)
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

    def __getILRMRouterName(self, spsession, interfaceName='lan0'):
        self.step.genStep('Get Router Name rtr1/rtr2/rtr3/... by interface name lan0/wan0/lan1/wan1/...')
        rtr_ret = ''
        response = spsession.execute('show running-config')
        rtr_config = response.split('\r\n')
        for row in rtr_config:
            if 'system router rtr' in row.strip() and 'create interface %s' % interfaceName in row.strip():
                self.step.genInfo("Matched for %s: %s" % (interfaceName, row.strip()))
                rtr_ret = re.findall(r"system router\s(\w+)", row.strip())[0]
                break
        return rtr_ret

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def verifyRelayFunctionalityOnClient(self,client_mac,interfaceName="eth1", release_req = False):
        # verify discover, offer, request, ack
        if release_req:
            self.step.genStep("From the LAN client initiate DHCP Discover message")
            dhcp_message = self.dhcpclient["tgsess"].execute(
                "/etc/dhcp/dhtest-master/dhtest  -i %s -m  %s -r" % (interfaceName, client_mac))
            self.step.genInfo(dhcp_message)
            assert_true("DHCP release sent" in dhcp_message)
            assert_true(client_mac in dhcp_message)
            return True
        else:
            self.step.genStep("From the LAN client initiate DHCP Discover message")
            dhcp_message = self.dhcpclient["tgsess"].execute("/etc/dhcp/dhtest-master/dhtest -i %s -m  %s" %(interfaceName,
                                                                                                      client_mac))
            self.step.genInfo(dhcp_message)
            """
                DHCP discover sent	 - Client MAC : 00:0c:29:7a:c1:75
                DHCP offer received	 - Offered IP : <redacted-ip>
                DHCP request sent	 - Client MAC : 00:0c:29:7a:c1:75
                DHCP ack received	 - Acquired IP: <redacted-ip>
            """

            assert_true("DHCP discover sent" in dhcp_message)
            assert_true("DHCP offer received" in dhcp_message)
            assert_true("DHCP request sent" in dhcp_message)
            assert_true("DHCP ack received" in dhcp_message)
            client_mac = []
            acquired_ip = []
            for line in dhcp_message.splitlines():
                mac = re.search(r'discover sent\t - Client MAC : (.*)', line)
                if mac:
                    client_mac.append(mac.group(1))
                ip = re.search(r'Acquired IP: (.*)', line)
                if ip:
                    acquired_ip.append(ip.group(1))

            clients = list(zip(acquired_ip, client_mac))
            return clients

    def restoreDHCPConfiguration(self, configvlan=False, vlansp=""):
        self.step.genStep("Set dhcp relay on appliances to none.")
        for x in range(self.sps.__len__()):
            json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[x])
            flag = False
            self.subinterfaceNO = 0
            for i in range(2):
                if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO].keys()):
                    json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"
                flag = True
                index = 1
                while json_data["modeIfs"][i]["applianceIPs"].__len__() > index:
                    if "vlan" in json_data["modeIfs"][i]["applianceIPs"][index]:
                        # self.step.genInfo(json_data["modeIfs"][i]["applianceIPs"])
                        # json_data["modeIfs"][i]["applianceIPs"][index] = {}
                        del json_data["modeIfs"][i]["applianceIPs"][index]
                    else:
                        index += 1

            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[x])
            self.step.genInfo(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.vrs[0]['vr_sess'].execute("conf t")
            self.vrs[0]['vr_sess'].execute("no ip local pool %s" % self.pppoe_config[0][5])
            self.vrs[0]['vr_sess'].execute("%s " % self.pool_before)
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove PPPoE interface %s" % self.pppoe_name)
            self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
            self.spsessions[0].execute('no interface %s virtual pppoe' % self.pppoe_name, timeout=90)
            self.spsessions[0].execute('no interface %s shutdown' % self.pppoe_if)
            self.spsessions[0].execute('wr m', timeout=90)
            time.sleep(10)

            self.step.genStep("Remove route")
            route_json = {"mgmt": []}
            appliancePostBySp(RestURL.NETWORK_ROUTES, route_json, self.sps[0])

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            self.restoreDHCPConfiguration()

            if self.reboot_required == 1:
                self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

