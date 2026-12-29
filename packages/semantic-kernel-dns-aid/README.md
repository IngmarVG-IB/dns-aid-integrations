# semantic-kernel-dns-aid

DNS-AID agent discovery and publishing as a Semantic Kernel plugin.

> Microsoft now develops Semantic Kernel's successor,
> [Microsoft Agent Framework](https://github.com/microsoft/agent-framework).

```python
from semantic_kernel import Kernel
from semantic_kernel_dns_aid import DnsAidPlugin

kernel = Kernel()
kernel.add_plugin(DnsAidPlugin(backend_name="route53"), plugin_name="dns_aid")
```

Publishing and unpublishing need a DNS backend. Pass `backend_name`, or set
`DNS_AID_BACKEND`. Discovery needs no credentials.
