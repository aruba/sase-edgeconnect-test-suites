import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_traffic_throughmgmtinterface_ilrm
]
class TestTrafficThroughMgmtInterfaceIlrm(ConfigurationCli, TestCase):
    """
    Test traffic through management interface when always send pass through traffic is enabled
    vxoa-3797:Test traffic through management interface when l2 return is enabled on inline-router mode
    Mode:ILRM
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
    def test_traffic_throughmgmtinterface(self):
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
        self.step.genStep('Generate traffic from Tga ===> Tga2')
        src_tg=self.tgs[0]
        self.spa_ip = self.tb_para['SP4_MGMT1'].strip()#spd_mgmt0
        src_tg['tgsess'].execute("ping %s > /dev/null &" % (self.spa_ip))
    def __packetcapture(self):
        self.step.genStep('capture packets on the appliance')
        current_file_content = self.spsession.execute("tcpdump -c 100 -e -i mgmt0 -B 4096").split('\n')
        ip,mac,seq={},{},{}   
        i,count=1,0        
        for packet in current_file_content:
           ip[i]=  re.findall( r'[0-9]+(?:\.[0-9]+){3}', packet)
           mac[i] =  re.findall(re.compile(r'(?:[0-9a-fA-F]:?){12}'),packet)
           seq[i] = re.findall(r' seq \d+',packet)
           i=i+1               
        for j in list(seq.keys()):
           for k in list(seq.keys())[1:]:
               if seq[k] == seq[j] and seq[k] and seq[j]:
                  if ip[j] == ip[k]:
                     if mac[j][0]==mac[k][1] and mac[j][1] == mac[k][0]:
                       count = count + 1 
                       if count >= 20:
                           break

        return count
    def __verification(self,count):
        if count >=20 :
          self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
          return False
        else :
          self.step.genStep('Alwayssendpassthroughtraffictosender working as expected')
          return True
    def tearDown(self):
        try:
            pingAbort(self.tgs[1])
            self.spsession.execute("system passthru-to-sender disable")
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

