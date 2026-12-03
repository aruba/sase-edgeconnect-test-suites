import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal
from conftest import assert_false
from conftest import assert_true

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_routepolicy_passthroughunshaped_bridge
]
class TestRoutepolicyAsPassthroughUnshapedBridge(ConfigurationCli, TestCase):
    """
    Test functionality using default route policy as  pass through unshaped.
    vxoa-3841:Test functionality using default route policy as pass through unshaped
    Mode:Bridge 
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
        self.bvi_if = 'lan0' if self.beyond_82 else 'bvi0'

    def test_routepolicy_passthroughunshaped_bridge(self):
        self.__configuration()
        self.__trafficgeneration()
        temp=self.__packetcapture()
        self.__verification(temp)
    def __configuration(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)
        self.step.genStep("configure default route policy with action as pass through unshaped")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through unshaped")  
        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender disable")
        self.spsession.execute("system passthru-to-sender enable")      
    def __trafficgeneration(self):
        self.step.genStep('Generate traffic from Tgc ===> Tga')
        pingAbort(self.tgs[2])
        pinging(self.tgs[2],self.tgs[0])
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
        return count
    def __verification(self,count):
        if count >=20 :
          self.step.genStep('Alwayssendpassthroughtraffictosender  working as expected')
          return True
        else :
          self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
          return False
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

