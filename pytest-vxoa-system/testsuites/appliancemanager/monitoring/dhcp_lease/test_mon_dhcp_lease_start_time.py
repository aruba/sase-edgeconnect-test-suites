import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import copy
import time

pytestmark = [
    pytest.mark.monitoring,
    pytest.mark.dhcp_lease,
    pytest.mark.test_mon_dhcp_lease_start_time
]
class TestMonDhcpLeaseStartTime(DhcpHelpers, SystemVxoaDhcpServerTemp,unittest.TestCase):
    """
    sel-1206:Verify the start time will be updated after waitting for x mins
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonDhcpLeaseStartTime(self):
        self.page = MonDhcpLease()
        self.step.genStep("Generated the testing data")
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        #self.lanInterfaceName = "bvi0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 300
        self.newLan0IP = (lab_credentials.get('ip_0675'))
        self.lanVlanId = 0
        self.reboot_required = False
        self.host = []
        self.staticIp = []
        self.staticMac = []
        self.deploymentjson_init = None
        self.interfacecontent_init = None

        self.tgs = createSpecificTgInfos(['tga', 'tgb'])
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.mac = self.getMacAddress(self.interfaceName)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        #ip1= '<redacted-ip>'
        ip1 = self.tb_para['SP1_APPIP']
        #nh1 = '<redacted-ip>'
        nh1 = self.tb_para['WANEM_DPIP1']
         #ip1= '<redacted-ip>'
        self.tg1 = self.tb_para['TG1_DPIP']

        self.step.genStep("Add route on tgb for keep connection to your computer. ")
        gateway = self.getGateway(tgsession=self.tgs[0]["tgsess"])
        self.step.genInfo("Get gateway ip address:%s" % gateway)
        self.addRouteForTg(tgsession=self.tgs[0]["tgsess"], gateway=gateway)

        self.step.genStep("Configure in-line route mode")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s label 4" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s security-mode 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip1, nh1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s security-mode 0" % ip1)
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")

        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = copy.deepcopy(json_data)
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genInfo("sys_info====%s" %sys_info)

        self.step.genStep("Configure lan0 as DHCP server on web deployment page")
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw, lanIp=sys_info["IP Address (%s)"%self.lanInterfaceName].split("/")[0], rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        time.sleep(10)

        self.step.genStep('Modify interface to enable dhcp client' )
        self.tgs[0]['tgsess'].execute('killall dhclient')
        self.tgs[0]['tgsess'].execute('dhclient eth%d'%self.interfaceNO)

        self.step.genStep("Get the the end time")
        before_start_time = self.page.tb.data(columns = [self.page.el['table def_start_time']])

        self.step.genStep("Wait for 600s")
        self.tgs[0]['tgsess'].execute('service network restart')
        self.tgs[0]['tgsess'].execute('killall dhclient')
        time.sleep(600)
        self.page.menu.select()

        self.step.genStep("The start time will be updated in 'DHCP Lease' page")
        after_start_time = self.page.tb.data(columns = [self.page.el['table def_start_time']])
        a_struct_time = time.mktime(time.strptime(after_start_time[0][0],'%d-%b-%y %H:%M'))
        b_struct_time = time.mktime(time.strptime(before_start_time[0][0],'%d-%b-%y %H:%M'))

        assert_true(float(a_struct_time)>=float(b_struct_time))

    def tearDown(self):
        try:
            self.step.genStep("Clear the testing data")
            self.tgs[0]['tgsess'].execute('service network restart')
            self.step.genStep("Close sp sessions")
            clearAllTgInfos(self.tgs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            list(map(lambda x: setSystemMode(x, 'bridge'), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))