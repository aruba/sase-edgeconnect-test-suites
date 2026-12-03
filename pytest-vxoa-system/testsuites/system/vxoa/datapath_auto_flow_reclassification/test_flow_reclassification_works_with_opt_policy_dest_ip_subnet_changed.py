import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_opt_policy_dest_ip_subnet_changed
]
class TestFlowReclassificationWorksWithOptPolicyDestIPSubnetChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28025: Change Destination IP/Subnet, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][3]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.tb_para['TG1_DPIP']
        self.tgb_eth1_ip = self.tb_para['TG2_DPIP']
        self.tgb_eth2_ip = self.tb_para['TG4_DPIP']
        self.source_ip_subnet1 = self.generateIpSubnet(self.tga_eth1_ip)
        self.dst_ip_subnet1 = self.generateIpSubnet(self.tgb_eth1_ip)
        self.dst_ip_subnet2 = self.generateIpSubnet(self.tgb_eth2_ip)
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][1]
        self.protocol = self.drive_data['protocol'][2]

    def generateIpSubnet(self,eth1_ip):
        return '.'.join(re.split(r'\.',eth1_ip)[0:3]) + ".0/24"

    def configOptPolicy(self):
        self.step.genStep('Add a opt policy priority with priority : %s,use tga.eth1 ip %s as Source IP/Subnet,tgb.eth1 ip %s as Destination IP/Subnet.' % (self.priority1,self.source_ip_subnet1,self.dst_ip_subnet1))
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority1)
        self.spsessions[0].execute('opt-map map1 %s match matchstr src_ip:%s,dst_ip:%s' % (self.priority1,self.source_ip_subnet1,self.dst_ip_subnet1))
        self.step.genStep('Set default opt rule')
        self.spsessions[0].execute('opt-map map1 %s set protocol-specific none network-memory balanced payload enable header enable tcp enable' % self.priority1)

    def updateOptPolicy(self):
        self.step.genStep('Update opt policy,change the Destination IP/Subnet to the tgb.eth2 IP/Subnet %s' % self.dst_ip_subnet2)
        self.spsessions[0].execute("opt-map map1 %s match matchstr src_ip:%s,dst_ip:%s" % (self.priority1,self.source_ip_subnet1,self.dst_ip_subnet2))

    def test_FlowReclassificationWorksWithOptPolicyDestIPSubnetChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a opt policy priority with priority 10,use tga.eth1 ip as Source IP/Subnet,tgb.eth1 ip as Destination IP/Subnet.
        3. Generate Traffic :ICMP
        4. Check the flow's Opt policy Priority is '10'.
        5. Update opt policy,change the Destination IP/Subnet to the tgb.eth2 IP/Subnet.
        6. Verify the flow's opt priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()
