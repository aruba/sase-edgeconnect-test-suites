import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestVerifyIpAddressChangedAfterLeaseTimeReachedAndIpRangeChanged,
    pytest.mark.skip()
]
class TestVerifyIpAddressChangedAfterLeaseTimeReachedAndIpRangeChanged(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3406:Verify ip address changed after lease time reached and ip range changed
    author: ytan
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 130
        self.lease = 300
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_TestVerifyIpAddressChangedAfterLeaseTimeReachedAndIpRangeChanged(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = copy.deepcopy(json_data)
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()

        self.systemVxoaDhcpServerTemp()
        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("ip is: %s" % ip1)
        self.step.genStep('Change dhcpd ip range to 140 ~ 150.')
        rangeStartNew = 140
        rangeEndNew = 150
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(re.split(r'\.',ip1)[0:3]) + ".%d" % rangeStartNew
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(re.split(r'\.',ip1)[0:3]) + ".%d" % rangeEndNew
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

        self.step.genStep('Sleep to wait for ip changed.')
        time.sleep(6*60)

        for i in range(20):
            ip_content = self.tgs[0]['tgsess'].execute("ifconfig %s" % self.interfaceName)
            self.step.genInfo(ip_content)
            ip = re.findall(r'inet addr:([.0-9]+).*', ip_content)
            if len(ip) >= 1:
                if ip1 == ip[0]:
                    self.step.genInfo("IP Address is not changed, continue to check IP Address renewed")
                    continue
                else:
                    self.step.genInfo('Ip address changed to:%s' % ip)
                    assert_true(int(re.split(r'\.', ip[0])[3]) >= rangeStartNew and int(
                        re.split(r'\.', ip[0])[3]) <= rangeEndNew)
                    break
            elif i == 10:
                assert_true(False, "Can't get ip address!")
            self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
            res = self.tgs[0]["tgsess"].execute_async("ifup %s" % self.interfaceName)
            while True:
                res = self.tgs[0]["tgsess"].execute_completed()
                if res:
                    break
                time.sleep(1)
            self.step.genInfo(res)
            time.sleep(10)

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

