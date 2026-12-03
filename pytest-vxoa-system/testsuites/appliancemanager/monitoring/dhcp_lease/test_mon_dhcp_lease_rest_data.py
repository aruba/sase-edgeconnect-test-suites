import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import copy

pytestmark = [
    pytest.mark.monitoring,
    pytest.mark.dhcp_lease,
    pytest.mark.test_mon_dhcp_lease_rest_data
]
class TestMonDhcpLeaseRestdata(DhcpHelpers, SystemVxoaDhcpServerTemp,unittest.TestCase):
    """
    sel-1199:Verify the UI data will be equals the Rest data
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonDhcpLeaseRestdata(self):
        self.page = MonDhcpLease()
        self.step.genStep("Generated the testing data")
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 110
        self.rangeEnd = 120
        self.lease = 3600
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

        self.step.genStep("Configure lan0 as DHCP server on web deployment page")
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw, lanIp=sys_info["IP Address (%s)"%self.lanInterfaceName].split("/")[0], rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        time.sleep(20)

        self.step.genStep('Modify interface to enable dhcp client' )
        #self.enableDHCPInterface(self.tgs[0],self.interfaceNO)
        self.tgs[0]['tgsess'].execute('killall dhclient')
        self.tgs[0]['tgsess'].execute('dhclient eth%d'%self.interfaceNO)
        time.sleep(160)

        self.page.menu.select()

        self.step.genStep("Verify the UI data is consistent with rest api")
        ui_data = self.page.tb.data()

        #end_ip = '<redacted-ip>'
        end_ip = '.'.join(self.newLan0IP.split('.')[0:3]) + "." + str(self.rangeEnd)
        rest = applianceGet(RestURL.DHCP_LEASES)
        rest_data =[['',rest[end_ip]['lease'],rest[end_ip]['state'],rest[end_ip]['mac'],datetime.datetime.fromtimestamp(rest[end_ip]['starts']).strftime('%d-%b-%y %H:%M'),datetime.datetime.fromtimestamp(rest[end_ip]['ends']).strftime('%d-%b-%y %H:%M')]]

        assert_equal(sorted(ui_data),sorted(rest_data))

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
