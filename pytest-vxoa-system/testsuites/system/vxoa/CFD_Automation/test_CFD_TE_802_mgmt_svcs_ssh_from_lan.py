import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_TE_802,
    pytest.mark.test_mgmt_svcs_ssh_from_lan_CFD_TE_802
]
class TestMgmtSvcsSSHFromLan(SystemVxoaTemp, TestCase):
    """
    VXOA-60565: CFD:VXOA-57529/TE-802: LAN side mgmt traffic to EC gets directed to WAN side.
    author: Jkumar
    Features Covered- MGMT service.
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.createBIO()
        self.sp1 = self.sps[0]
        self.applyBIO(BIO="Catchall", sps=[self.sps[0], self.sps[2]])
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.traffic_endpoints = self.drive_data['traffic_endpoints']
        self.flow_ips = self.drive_data['flow_ips1']
        self.localtg1sess = createSpecificTgInfos([self.traffic_endpoints[2]], 'full')[0]["tgsess"]
        self.appliance_username=self.sp1['login']
        self.appliance_password = self.sp1['password']
        self.rest = GmsRest()
        self.netpk1 = self.rest.getAppliancesNepk(self.sp1['name'])

    def GetFlowDetail(self, netpk=None, src=None, dst=None, protocol=None, port=None, vrf1=None, vrf2=None,
                          dscp="any", zone1=None, zone2=None, nouptime=None, dest_port=None, uptime=None,
                          start_time=None, end_time=None, application=None):
        # get specific flow details with sequence id and flow id
        if uptime and start_time and end_time:
            self.url = "flow/" + netpk + "/q?ip1=" + src + "&&&ip2=" + dst + "&&port2=" + dest_port + "&termStartTime=" + str(
                start_time) + "000&termEndTime=" + str(
                end_time) + "000&ipEitherFlag=false&portEitherFlag=false&&&&&&protocol=tcp&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=falsec&uptime=termCustom&&bytes=total&duration=any&&maxFlows=10000&_=1636524414110"
        else:
            self.url = "flow?" + "nePk="+netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + dest_port + "&ipEitherFlag=true&portEitherFlag=true&application="+application+"&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=term5m&bytes=total&duration=any"
        logger.info(self.url)
        self.af1 = getGmsRestSession(self.url)
        logger.info(self.af1)
        if len(self.af1["flows"]) >= 1:
            for i in self.af1["flows"]:
                if dst in i:
                    id = i[0]
                    seq = i[1]
                    break
                else:
                    return False
            self.getflowurl = "flow/flowDetails2?" + "nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            logger.info(self.af2)
            return self.af2
        else:
            logger.info("Flow not found")
            return False

    def verify_appliancelogin_from_tg(self, tgsession, applianceIP, username=None, password=None, timeout=20):
        """
            Verify appliance login on given interface ip address from tgs
        """
        if username is None:
            username = self.appliance_username
        if password is None:
            password = self.appliance_password

        etx = '\x03'  # <Ctrl+C>
        self.step.genInfo('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, applianceIP))
        tgsession.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                       % (password, username, applianceIP), timeout=timeout)
        time.sleep(5)
        ret = tgsession.execute('en', timeout=timeout)
        self.step.genInfo("CLI: %s" % ret)
        if ' #' in ret:
            self.step.genInfo("Logged in, return True")
            res = tgsession.execute('exit', timeout=10)
            return True

    def test_mgmt_svcs_ssh_from_lan(self):
        self.step.genStep('Verifying SSH to appliance lan2 interface from local tga')
        assert_true(self.verify_appliancelogin_from_tg(self.localtg1sess, self.tb_params["ecva_lan2_ip"]))
        time.sleep(30)
        self.step.genStep('Verifying SSH to appliance traffic sent back to lan0')
        out = self.GetFlowDetail(src=self.flow_ips[0], dst=self.tb_params["ecva_lan2_ip"], netpk=self.netpk1, protocol="tcp", dest_port="22", application="ssh")
        #assert_true(True,'lan0' in out[0]['General']['Route'][20]['WAN routing'])
        flag = None
        for i in out[0]['General']['Route']:
            if i.get("WAN routing"):
                assert_true("lan0" in i['WAN routing'])
                flag = "Verified"
        assert_true(flag == "Verified", "Failed to check WAN routing")


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.localtg1sess.close()



