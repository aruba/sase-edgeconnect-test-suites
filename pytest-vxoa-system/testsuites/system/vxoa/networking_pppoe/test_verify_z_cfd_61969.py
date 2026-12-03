import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gms_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.test_verifyCFD61969
]
class test_verifyCFD61969(TestCase):
    """
    VXOA-62147     TE-966 CFD Automation of VXOA-61969  IP address flaps on wan0 pppoe interface
    author: Pavan JH

    Category/group:     systemtest_vxoa_pppoe,networking_pppoe_mini,test_verifyCFD61969
    Feature:            PPPoE
    CFD:                VXOA-61969 and TE-966
    Supported version:  NA

    Testcases:
    1.Verify PPP creation on appliances for wan0 and wan1
    2.Vefify PPP sessions are established and IP address is acquired via IPCP
    3.Wait for 5 minutes and recheck the ppp interface/session/ip address status -- they should not be down

    Steps:
    1. Configure PPPoE on wan0  and wan1 interfaces of appliance ecv-B
    2. Configure PPPoE server on cisco VRs [rtrB1 & rtrB2] devices and PPPoE client on SP wan0 & wan1 interfaces
    3. Check if the both wan0-ppp0 and wan1-ppp1 PPPoE interfaces are  up and Session is established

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
        self.vrs_name = self.drive_data['vrs_name']
        self.vrs = createSpecificVRInfo(self.vrs_name)

        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        self.vxb_wan1 = self.tb_params['vxb-wan1-ip']

        # PPPoE settings
        self.pool_address = self.drive_data['pool_address'][0]
        self.pppoe_rtr = self.drive_data['pppoe_rtr']
        self.exp_ip = self.drive_data['pp_pool_address']
        self.pp_id = self.drive_data['pp_id']
        self.pp_if = self.drive_data['pp_if']
        self.pp_usr = self.drive_data['pp_usr']
        self.pp_pwd = self.drive_data['pp_pwd']
        self.pp_auth = self.drive_data['pp_auth']
        self.pp_pool_address = self.drive_data['pp_pool_address']
        self.pool_before = []
        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pp_usr[0], self.pp_pwd[0], 'bba1', 1, 2, 'pool1', self.vxb_wan0],
            [self.pp_usr[1], self.pp_pwd[1], 'bba1', 1, 2, 'pool1', self.vxb_wan1]
        ]

    def create_pppoe(self,iface,ppp_name,usr,pwd):

        self.step.genStep("Create PPP0 interface on the appliance via GMS ")
        self.step.genInfo("=====================================================")
        ppp_config = {
                    ppp_name: {
                                "DNS2": "0.0.0.0",
                                "DNS1": "0.0.0.0",
                                "DEFAULTROUTE": False,
                                "PING": 0,
                                "CLAMPMSS": 1412,
                                "DEMAND": False,
                                "CONNECT_POLL": 2,
                                "UNIT": int(ppp_name.lstrip("ppp")),
                                "ACNAME": "",
                                "PPPOE_TIMEOUT": 80,
                                "LINUX_PLUGIN": "/etc/ppp/plugins/rp-pppoe.so",
                                "ETH": iface,
                                "PASSWORD": pwd,
                                "CONNECT_TIMEOUT": 30,
                                "DNSTYPE": "NOCHANGE",
                                "RETRY_ON_FAILURE": True,
                                "FIREWALL": 0,
                                "PPPD_EXTRA": "",
                                "PEERDNS": False,
                                "PPPOE_EXTRA": "",
                                "SERVICENAME": "",
                                "SYNCHRONOUS": False,
                                "USERNAME": usr,
                                "self": ppp_name,
                                "LCP-INTERVAL": 20,
                                "LCP-FAILURE": 3
                            }
                    }
        postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % self.b_ne, ppp_config)
        time.sleep(60)

    def test_verifywan0wan1PPPoE(self):

        self.step.genStep("Get appliance deployment APIs ")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        json_data_with_wan0 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        self.step.genInfo(json_data_with_wan0)

        for i in range(2):
            self.step.genStep("Config PPPoE on VR %s" % self.vrs_name[i])
            self.step.genInfo("=========================================")
            configVRPPPoE(self.vrs[i]['vr_sess'], self.pppoe_config[1], self.pp_auth[1])
            time.sleep(60)
            self.vrs[i]['vr_sess'].execute("conf t")
            self.pool_before.append(self.vrs[i]['vr_sess'].execute("do show run | include  ip local pool"))
            self.vrs[i]['vr_sess'].execute("no ip local pool %s" % self.pppoe_config[i][5])
            self.vrs[i]['vr_sess'].execute("ip local pool pool1 %s " % self.pp_pool_address[i])
            self.vrs[i]['vr_sess'].execute("do clear ppp all ")
            self.ret_3 = self.vrs[i]['vr_sess'].execute("do show ip local pool")
            self.step.genStep("show ppp local pool : %s" % self.ret_3)

        #config ppp on appliance
        self.create_pppoe(self.pp_if[0], self.pp_id[0], self.pp_usr[0], self.pp_pwd[0])
        self.create_pppoe(self.pp_if[1], self.pp_id[1], self.pp_usr[1], self.pp_pwd[1])

        self.step.genStep("Configure PPP0-wano & ppp1-wan1 interface  in deploy page")
        self.step.genInfo("===========================================================")
        for i in json_data_with_wan0["modeIfs"]:
            if i["ifName"] == self.pp_if[0]:
                i["ifName"] = self.pp_id[0]
                logger.info(i["applianceIPs"][0]["ip"])
                for j in i["applianceIPs"]:
                    j["ip"] = ""
                    j["wanNexthop"] = ""
                    j["mask"] = ""
                    j["dhcp"] = True
            elif i["ifName"] == self.pp_if[1]:
                i["ifName"] = self.pp_id[1]
                logger.info(i["applianceIPs"][0]["ip"])
                for j in i["applianceIPs"]:
                    j["ip"] = ""
                    j["wanNexthop"] = ""
                    j["mask"] = ""
                    j["dhcp"] = True
        validate = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, json_data_with_wan0)
        self.step.genInfo("%s" % validate)
        time.sleep(20)

        self.step.genStep("Verify PPP session output on VRs ")
        self.step.genInfo("=========================================")
        for i in range(2):
            self.ret_4 = self.vrs[i]['vr_sess'].execute("do show  ppp all ")
            self.step.genStep("show ppp all output : %s" % self.ret_4)

        self.step.genStep("Verify PPP interface status and ppp ip")
        self.step.genInfo("=========================================")
        for i in range(2):
            self.__verifyPPPoE_intf_status(self.spsessions[0], exp_cnt=2)
            self.__verify_intf_ip(self.spsessions[0], self.pp_id[i], self.exp_ip[i])

        self.step.genStep("Sleeping for 5 minutes")
        self.step.genInfo("=========================================")

        time.sleep(300)

        self.step.genStep(" Checking ppp status after 5 minutes  to see if any interface has gone down ##")
        self.step.genInfo("==============================================================================")

        for i in range(2):
            self.ret_4 = self.vrs[i]['vr_sess'].execute("do show  ppp all ")
            self.step.genStep("show ppp all output : %s" % self.ret_4)

        self.step.genStep("Verify PPP interface status and ppp ip")
        self.step.genInfo("=========================================")
        for i in range(2):
            self.__verifyPPPoE_intf_status(self.spsessions[0], exp_cnt=2)
            self.__verify_intf_ip(self.spsessions[0], self.pp_id[i], self.exp_ip[i])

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
            for i in range(2):
                self.vrs[i]['vr_sess'].execute("conf t")
                self.vrs[i]['vr_sess'].execute("no ip local pool %s" % self.pppoe_config[i][5])
                self.vrs[i]['vr_sess'].execute("%s " % self.pool_before[i])
                self.step.genStep('Close VRs.')

            clearAllVRInfo(self.vrs)

            for i in range(2):
                self.step.genStep("Remove PPPoE interface %s" % self.pp_id[i])
                self.spsessions[0].execute('no system router %s' % self.pppoe_rtr[i])
                self.spsessions[0].execute('no interface %s virtual pppoe' % self.pp_id[i], timeout=90)
                self.spsessions[0].execute('no interface %s shutdown' % self.pp_if[i])
                self.spsessions[0].execute('wr m', timeout=90)
                time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.step.genInfo("=========================================")
            self.__restoreInterfaces(0)

            self.step.genStep('Close Appliances.')
            self.step.genInfo("=========================================")
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

