import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestVerifyCurrentPPPoENotSupportACName
]
class TestVerifyCurrentPPPoENotSupportACName(TestCase):
    """
    VXOA-23806 - Current PPPoE implementation does not support setting up ACNAME and Service Name

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genInfo("sps: %s" % self.sps)
        # VRs
        self.vrs_name = ['autop-rtrB1', 'autop-rtrB2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        self.vxb_wan1 = self.tb_params['vxb-wan1-ip']
        # PPPoE settings
        self.pppoe_usr = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_ac = 'ac1'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_usr, self.pppoe_pwd, 'global', 1, 2, 'pool1', self.vxb_wan0],
            [self.pppoe_usr, self.pppoe_pwd, 'global', 1, 2, 'pool1', self.vxb_wan1]
        ]
        self.pppoe_init = [
            # ['VR', 'id', 'name', 'interface', 'rtr', 'user', 'pwd']
            [0, 0, 'ppp0', 'wan0', 'rtr5', self.pppoe_usr, self.pppoe_pwd],
            [1, 1, 'ppp1', 'wan1', 'rtr6', self.pppoe_usr, self.pppoe_pwd]
        ]
        # Set/Enable the Access Concentrator name for PPPoE connections
        self.ac_names = ['', 'ac1', 'ac2']
        # we need to reboot appliance after PPPoE init FAIL
        self.reboot_required = 1

    def test_VerifyCurrentPPPoENotSupportACName(self):
        self.step.genStep("Remove wan0,wan1 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        self.step.genStep("Test config PPPoE on different WAN interfaces: wan0/wan1")
        for pppoe in self.pppoe_init:
            self.vrs = createSpecificVRInfo(self.vrs_name)
            ppp_name = pppoe[2]
            self.step.genStep("Test PPPoE %s" % ppp_name)

            vr_id = pppoe[0]
            self.step.genStep("Config PPPoE %s on VR: %s" % (ppp_name, self.vrs_name[vr_id]))
            configVRPPPoE(self.vrs[vr_id]['vr_sess'], self.pppoe_config[vr_id], self.pppoe_auth, self.pppoe_ac)

            for ac_name in self.ac_names:
                self.step.genStep("Test PPPoE %s with AC NAME('%s')" % (ppp_name, ac_name))
                # Use VXOA REST API instead of CLI because we can NOT add AC NAME through CLI
                self.__addPPPoEByApplianceREST(0, pppoe, ac_name)
                self.__recommendWaitTime()

                ppp_state = self.__getPPPoEStateByApplianceREST(0, ppp_name)
                if ac_name =='' or ac_name == self.pppoe_ac:
                    assert_equal(ppp_state[ppp_name]['is_up'], True)
                    assert_true(ppp_state[ppp_name]['local_ip'] != '0.0.0.0')
                else:
                    assert_equal(ppp_state[ppp_name]['is_up'], False)
                    assert_equal(ppp_state[ppp_name]['local_ip'], '0.0.0.0')

                # Set reboot required flag for teardown
                self.reboot_required = 0

                self.__removePPPoE(0, ppp_name)
                self.__recommendWaitTime()

    def __addPPPoEByApplianceREST(self, sp, ppp_config, ac_name):
        self.step.genStep("Add PPPoE %s by VXOA REST API with AC NAME('%s')" % (ppp_config[2], ac_name))
        json_data = {}
        json_data[ppp_config[2]] = {
            "DNS2":"0.0.0.0",
            "DNS1":"0.0.0.0",
            "DEFAULTROUTE":False,
            "PING":0,
            "CLAMPMSS":1412,
            "DEMAND":False,
            "CONNECT_POLL":2,
            "UNIT": ppp_config[1],
            "ACNAME":"%s" % ac_name,
            "PPPOE_TIMEOUT":80,
            "LINUX_PLUGIN":"/etc/ppp/plugins/rp-pppoe.so",
            "ETH":"%s" % ppp_config[3],
            "CONNECT_TIMEOUT":30,
            "DNSTYPE":"NOCHANGE",
            "RETRY_ON_FAILURE":True,
            "FIREWALL":0,
            "PPPD_EXTRA":"",
            "PEERDNS":False,
            "PPPOE_EXTRA":"",
            "SERVICENAME":"",
            "SYNCHRONOUS":False,
            "USERNAME":"%s" % ppp_config[5],
            "PASSWORD":"%s" % ppp_config[6],
            "self":"%s" % ppp_config[2],
            "LCP-INTERVAL":20,
            "LCP-FAILURE":3
        }
        self.step.genInfo("json_data: %s" % json_data)
        ret = appliancePostBySp(RestURL.PPPOE_CONFIG, json_data, self.sps[sp])
        self.step.genInfo("Add PPPoE ret: %s" % ret)
        assert_equal(200, int(ret['rc']))
        return ret

    def __removePPPoE(self, sp, ppp_name):
        self.step.genStep("Delete PPPoE %s from appliance: %s" % (ppp_name, self.sp_name[0]))
        self.spsessions[0].execute('no interface %s virtual pppoe' % ppp_name, timeout=90)
        self.spsessions[0].execute('wr m', timeout=90)
        time.sleep(10)

    def __recommendWaitTime(self, wait=90):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait for some time while adding and removing PPPoE interfaces")
        self.step.genStep("Sleep %s seconds" % wait)
        time.sleep(wait)

    def __getPPPoEStateByApplianceREST(self, sp, ppp_name):
        self.step.genStep("Get PPPoE(%s) state by VXOA REST API" % ppp_name)
        # PPPoE REST API get 404 error, modified script to retry REST API 10 time
        # ret = applianceGetBySp(RestURL.PPPOE_STATE, self.sps[sp])
        try_times = 1
        ret = None
        while (try_times < 10):
            try:
                ret = applianceGetBySp(RestURL.PPPOE_STATE, self.sps[sp])
            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                self.step.genInfo('applianceGetBySp failed with error. Tried %d times.' % (try_times))
                try_times += 1
                time.sleep(5)
                continue
            break
        self.step.genInfo("Get PPPoE state ret: %s" % ret)
        return ret

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m')
        self.spsessions[sp].execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 45 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(45)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove PPPoE interfaces")
            for pppoe in self.pppoe_init:
                self.spsessions[0].execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
                self.spsessions[0].execute('wr m', timeout=90)
                time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            if self.reboot_required == 1:
                self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)