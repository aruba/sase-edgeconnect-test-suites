import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_ongoingtraffic_disablealwayssendpttraffic_bridge
]
class TesttrafficDisableAlwayssendpttrafficBridge(ConfigurationCli, TestCase):
    """
    Test ongoing traffic after disabling the Alwayssendpassthroughtraffictosender.
    vxoa-3837:Test ongoing traffic after disabling the Alwayssendpassthroughtraffictosender
    author: skandula
    """   
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('c'))
    def test_ongoingtraffic_disablealwayssendpttraffic_bridge(self):
        self.__configuration()
        self.__enable()
        self.__trafficgeneration()
        self.__disable()
        time.sleep(10)
        temp=self.__packetcapture()
        assert_true(self.__verification(temp))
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
        pinging(self.tgs[2],self.tgs[0])
    def __packetcapture(self):
        self.step.genStep('capture packets on the appliance')
        current_file_content = self.spsession.execute("tcpdump -c 100 -e -i lan0 icmp -B 4096").split('\n')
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
        if count >=15 :
          self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
          return False
        else :
          self.step.genStep('Alwayssendpassthroughtraffictosenderaffictosender working as expected')
          return True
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

