from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.appliancemanager.policy import Policy

class NatPolicy(Policy):
    def __init__(self):
        super(NatPolicy, self).__init__(["Configuration", "NAT Policies"])
        self.el = self.be.el['vxoa_conf_nat_policy']
        self.ens = self.be.el['vxoa_conf_policy']
        self.tb(index=self.el['table priority'])
