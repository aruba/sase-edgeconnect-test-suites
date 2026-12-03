import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_ongoingtraffic_enablealwayssendpttraffic_bridge,
    pytest.mark.skip()
]
class TestOngoingtrafficEnableAlwayssendpttrafficBridge(ConfigurationCli, TestCase):
    """
    Test ongoing traffic enabling the Alwayssendpassthroughtraffictosender.
    Mode : Bridge 
    vxoa-3838:Test ongoing traffic enabling the Alwayssendpassthroughtraffictosender
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('c'))
        # VXOA
        self.beyond_82 = compareApplianceVersion(self.spsession, '8.2')
        # To see any packets you will need to tcpdump the bridge ports, not the BVI device itself on VXOA 8.2+.
        self.bvi_if = 'wan0' if self.beyond_82 else 'bvi0'

    def test_ongoingtraffic_enablealwayssendpttraffic_bridge(self):
        self.__disable()
        self.__configuration()
        time.sleep(10)
        self.__enable()
        self.__verifyL2Return()

    def __configuration(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)
        self.step.genStep("configure default route policy with action as pass through unshaped")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through unshaped")

    def __disable(self):
        self.step.genStep('Disable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender disable")

    def __enable(self):
        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender enable")

    def __trafficgeneration(self):
        self.step.genStep('Generate traffic from Tgc ===> Tga')
        pingAbort(self.tgs[2])
        pinging(self.tgs[2], self.tgs[0])

    def __packetcapture(self):
        self.step.genStep('capture packets on the appliance')
        current_file_content = self.spsession.execute("tcpdump -c 500 -e -i %s icmp -B 4096" % self.bvi_if).split('\n')
        ip,mac,seq,type={},{},{},{}   
        i,count=1,0                 
        for packet in current_file_content[3:-1]:
            ip[i]=  re.findall( r'[0-9]+(?:\.[0-9]+){3}', packet)
            mac[i] =  re.findall(re.compile(r'(?:[0-9a-fA-F]:?){12}'),packet)
            seq[i] = re.findall(r' seq \d+',packet)
            type[i]= re.findall( r'.* echo (.*?) .*', packet, re.M|re.I)
            i=i+1
        for j in list(seq.keys()):
            for k in list(seq.keys())[j:]:
                if type[j]== type[k]:
                    if seq[k] == seq[j] and seq[k] and seq[j]:
                        if ip[j] == ip[k]:
                            count = count + 1
                            if count >= 15:
                                break
        self.step.genInfo('ip: %s' % ip)
        self.step.genInfo('mac: %s' % mac)
        self.step.genInfo('seq: %s' % seq)
        self.step.genInfo('type: %s' % type)
        self.step.genInfo('count: %s' % count)
        return count

    def __verification(self, count):
        if count >= 15:
            self.step.genStep('Alwayssendpassthroughtraffictosender  working as expected')
            return True
        else:
            self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
            return False

    def __verifyL2Return(self):
        self.step.genStep('Generate traffic from tgc to tga')
        pingAbort(self.tgs[2])
        cmd = "nohup tcpdump -i eth1 host %s -c 10 -B 4096 > /tmp/vxoa-3838.txt &" % self.tgs[0]['datapath_ip']
        self.tgs[2]["tgsess"].execute(cmd)

        ret_p = self.tgs[2]["tgsess"].execute("ping %s -c 10" % self.tgs[0]['datapath_ip'])
        time.sleep(30)
        self.step.genInfo(ret_p)

        self.step.genStep('Verify flow')
        self.spsession.execute("sh active-flows")

        self.tgs[2]["tgsess"].execute("killall tcpdump")
        ret_t = self.tgs[2]["tgsess"].execute("cat /tmp/vxoa-3838.txt")

        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")

        self.step.genInfo(("ret_t.count('skl2-tgc > " + lab_credentials.get('ip_1110') + "')==10"))
        assert_true(ret_t.count(('skl2-tgc > ' + lab_credentials.get('ip_1110'))) == 10)

        self.step.genInfo("ret_t.count('ICMP echo request')==10")
        assert_true(ret_t.count('ICMP echo request') == 10)

        self.step.genInfo("ret_t.count('ICMP echo reply')==0")
        assert_true(ret_t.count('ICMP echo reply') == 0)

        self.step.genInfo("ret_p.count('Time to live exceeded')==10")
        assert_true(ret_p.count('Time to live exceeded') == 10)

    def tearDown(self):
        try:
            pingAbort(self.tgs[2])
            self.spsession.execute("system passthru-to-sender disable")
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
