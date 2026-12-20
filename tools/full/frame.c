// Bounded Vulkan 1.3 graphics sequence. Process exit releases all Vulkan objects.
#include <vulkan/vulkan.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#define CHECK(expr) do { if (!(expr)) { fprintf(stderr,"failed line %d: %s\n",__LINE__,#expr); exit(1); } } while(0)
#define VK(expr) CHECK((expr)==VK_SUCCESS)
enum { SIZE=1536*2048*4 };
static VkDevice d;
static VkPhysicalDeviceMemoryProperties mem;

static VkDeviceMemory allocate(VkMemoryRequirements req, VkMemoryPropertyFlags flags) {
    VkDeviceMemory m;
    for (unsigned i=0;i<mem.memoryTypeCount;i++) {
        if ((req.memoryTypeBits & (1u<<i)) && (mem.memoryTypes[i].propertyFlags & flags)==flags) {
            VK(vkAllocateMemory(d,&(VkMemoryAllocateInfo){VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,
                .allocationSize=req.size,.memoryTypeIndex=i},NULL,&m));
            return m;
        }
    }
    exit(2);
}

static VkShaderModule shader(const char *name) {
    uint32_t code[4096];
    FILE *f=fopen(name,"rb");
    CHECK(f);
    size_t n=fread(code,1,sizeof code,f);
    CHECK(n && !(n%4) && feof(f));
    fclose(f);
    VkShaderModule s;
    VK(vkCreateShaderModule(d,&(VkShaderModuleCreateInfo){VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,
        .codeSize=n,.pCode=code},NULL,&s));
    return s;
}

int main(int argc,char **argv) {
    CHECK(argc==2);
    const char *orientation=getenv("J210_LANDSCAPE");
    int landscape=orientation && !strcmp(orientation,"1");
    const int W=landscape ? 2048 : 1536, H=landscape ? 1536 : 2048;
    VkInstance inst;
    VK(vkCreateInstance(&(VkInstanceCreateInfo){VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,
        .pApplicationInfo=&(VkApplicationInfo){VK_STRUCTURE_TYPE_APPLICATION_INFO,.apiVersion=VK_API_VERSION_1_3}},NULL,&inst));
    VkPhysicalDevice gpu;
    uint32_t count=1;
    VK(vkEnumeratePhysicalDevices(inst,&count,&gpu));
    CHECK(count==1);
    VkPhysicalDeviceProperties props;
    vkGetPhysicalDeviceProperties(gpu,&props);
    printf("Vulkan %s\n",props.deviceName);
    fflush(stdout);
    if (!strcmp(argv[1],"cpu")) CHECK(props.deviceType==VK_PHYSICAL_DEVICE_TYPE_CPU);
    else {
        CHECK(!strcmp(argv[1],"agx") && props.deviceType==VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU);
        CHECK(!strcmp(props.deviceName,"Apple A12 (G11P 11)"));
        CHECK(props.vendorID==0x106b || props.vendorID==VK_VENDOR_ID_MESA);
        int opened=0;
        for(int i=0;i<1024;i++) {
            char fd[64],path[256]={0};
            snprintf(fd,sizeof fd,"/proc/self/fd/%d",i);
            if(readlink(fd,path,sizeof(path)-1)>0 && !strcmp(path,"/dev/dri/renderD128")) opened=1;
        }
        CHECK(opened);
    }
    vkGetPhysicalDeviceMemoryProperties(gpu,&mem);
    VkQueueFamilyProperties families[32];
    count=32;
    vkGetPhysicalDeviceQueueFamilyProperties(gpu,&count,families);
    unsigned q=0;
    while(q<count && !(families[q].queueFlags & VK_QUEUE_GRAPHICS_BIT)) q++;
    CHECK(q<count);
    VkPhysicalDeviceDynamicRenderingFeatures dynamic={VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DYNAMIC_RENDERING_FEATURES,.dynamicRendering=1};
    VkDeviceQueueCreateInfo qi={VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,.queueFamilyIndex=q,.queueCount=1,.pQueuePriorities=&(float){1}};
    VK(vkCreateDevice(gpu,&(VkDeviceCreateInfo){VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,.pNext=&dynamic,
        .queueCreateInfoCount=1,.pQueueCreateInfos=&qi},NULL,&d));
    VkQueue queue;
    vkGetDeviceQueue(d,q,0,&queue);
    VkFormat fmt=VK_FORMAT_R8G8B8A8_UNORM;
    VkImage img;
    VkExtent3D extent={W,H,1};
    VK(vkCreateImage(d,&(VkImageCreateInfo){VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO,.imageType=VK_IMAGE_TYPE_2D,
        .format=fmt,.extent=extent,.mipLevels=1,.arrayLayers=1,.samples=1,
        .usage=VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT|VK_IMAGE_USAGE_TRANSFER_SRC_BIT},NULL,&img));
    VkMemoryRequirements req;
    vkGetImageMemoryRequirements(d,img,&req);
    VK(vkBindImageMemory(d,img,allocate(req,0),0));
    VkImageView view;
    VkImageSubresourceRange range={VK_IMAGE_ASPECT_COLOR_BIT,0,1,0,1};
    VK(vkCreateImageView(d,&(VkImageViewCreateInfo){VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO,
        .image=img,.viewType=VK_IMAGE_VIEW_TYPE_2D,.format=fmt,.subresourceRange=range},NULL,&view));
    VkBuffer buf;
    VK(vkCreateBuffer(d,&(VkBufferCreateInfo){VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,
        .size=SIZE,.usage=VK_BUFFER_USAGE_TRANSFER_DST_BIT},NULL,&buf));
    vkGetBufferMemoryRequirements(d,buf,&req);
    VkDeviceMemory host=allocate(req,VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
    VK(vkBindBufferMemory(d,buf,host,0));
    VkPipelineLayout layout;
    VK(vkCreatePipelineLayout(d,&(VkPipelineLayoutCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,
        .pushConstantRangeCount=1,.pPushConstantRanges=&(VkPushConstantRange){VK_SHADER_STAGE_FRAGMENT_BIT,0,4}},NULL,&layout));
    VkPipelineShaderStageCreateInfo stages[]={
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_VERTEX_BIT,.module=shader("vert.spv"),.pName="main"},
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_FRAGMENT_BIT,.module=shader("frag.spv"),.pName="main"}};
    VkRect2D rect={{0,0},{W,H}};
    VkPipelineRenderingCreateInfo rendering={VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO,.colorAttachmentCount=1,.pColorAttachmentFormats=&fmt};
    VkGraphicsPipelineCreateInfo pipeline={VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO,
        .pNext=&rendering,.stageCount=2,.pStages=stages,.layout=layout,
        .pVertexInputState=&(VkPipelineVertexInputStateCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO},
        .pInputAssemblyState=&(VkPipelineInputAssemblyStateCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO,.topology=VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST},
        .pViewportState=&(VkPipelineViewportStateCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO,
            .viewportCount=1,.pViewports=&(VkViewport){0,0,W,H,0,1},.scissorCount=1,.pScissors=&rect},
        .pRasterizationState=&(VkPipelineRasterizationStateCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO,.lineWidth=1},
        .pMultisampleState=&(VkPipelineMultisampleStateCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO,.rasterizationSamples=1},
        .pColorBlendState=&(VkPipelineColorBlendStateCreateInfo){VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO,
            .attachmentCount=1,.pAttachments=&(VkPipelineColorBlendAttachmentState){.colorWriteMask=15}}};
    VkPipeline pipe;
    VK(vkCreateGraphicsPipelines(d,0,1,&pipeline,NULL,&pipe));
    VkCommandPool pool;
    VK(vkCreateCommandPool(d,&(VkCommandPoolCreateInfo){VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,.queueFamilyIndex=q},NULL,&pool));
    VkCommandBuffer cmd;
    VK(vkAllocateCommandBuffers(d,&(VkCommandBufferAllocateInfo){VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,
        .commandPool=pool,.commandBufferCount=1},&cmd));
    VkFence fence;
    VK(vkCreateFence(d,&(VkFenceCreateInfo){VK_STRUCTURE_TYPE_FENCE_CREATE_INFO},NULL,&fence));
    void *pixels;
    VK(vkMapMemory(d,host,0,SIZE,0,&pixels));
    for(uint32_t shift=0;shift<24;shift++) {
        if(shift) {
            VK(vkResetFences(d,1,&fence));
            VK(vkResetCommandPool(d,pool,0));
        }
        memset(pixels,0,SIZE);
        VK(vkBeginCommandBuffer(cmd,&(VkCommandBufferBeginInfo){VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO}));
        VkImageMemoryBarrier barrier={VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER,.image=img,.subresourceRange=range,
            .newLayout=VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,.dstAccessMask=VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
            .srcQueueFamilyIndex=VK_QUEUE_FAMILY_IGNORED,.dstQueueFamilyIndex=VK_QUEUE_FAMILY_IGNORED};
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT,VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,0,0,NULL,0,NULL,1,&barrier);
        VkRenderingAttachmentInfo att={VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO,.imageView=view,
            .imageLayout=barrier.newLayout,.loadOp=VK_ATTACHMENT_LOAD_OP_DONT_CARE,.storeOp=VK_ATTACHMENT_STORE_OP_STORE};
        vkCmdBeginRendering(cmd,&(VkRenderingInfo){VK_STRUCTURE_TYPE_RENDERING_INFO,.renderArea=rect,
            .layerCount=1,.colorAttachmentCount=1,.pColorAttachments=&att});
        vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pipe);
        vkCmdPushConstants(cmd,layout,VK_SHADER_STAGE_FRAGMENT_BIT,0,4,&shift);
        vkCmdDraw(cmd,3,1,0,0);
        vkCmdEndRendering(cmd);
        barrier.oldLayout=barrier.newLayout;
        barrier.newLayout=VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
        barrier.srcAccessMask=barrier.dstAccessMask;
        barrier.dstAccessMask=VK_ACCESS_TRANSFER_READ_BIT;
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,0,0,NULL,0,NULL,1,&barrier);
        vkCmdCopyImageToBuffer(cmd,img,barrier.newLayout,buf,1,&(VkBufferImageCopy){
            .imageSubresource={VK_IMAGE_ASPECT_COLOR_BIT,0,0,1},.imageExtent=extent});
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,
            &(VkMemoryBarrier){VK_STRUCTURE_TYPE_MEMORY_BARRIER,.srcAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT,
            .dstAccessMask=VK_ACCESS_HOST_READ_BIT},0,NULL,0,NULL);
        VK(vkEndCommandBuffer(cmd));
        VK(vkQueueSubmit(queue,1,&(VkSubmitInfo){VK_STRUCTURE_TYPE_SUBMIT_INFO,.commandBufferCount=1,.pCommandBuffers=&cmd},fence));
        VK(vkWaitForFences(d,1,&fence,1,7000000000ULL));
        for(int y=0;y<H;y++) for(int x=0;x<W;x++){
            unsigned char expected[]={(x+shift)&255,y&255,(((x+shift)^y)&32)*7,255};
            CHECK(!memcmp((unsigned char*)pixels+4*(y*W+x),expected,4));
        }
    }
    puts("24 distinct RGBA frames verified");
    FILE *out=fopen("frame.rgba","wb");
    CHECK(out && fwrite(pixels,1,SIZE,out)==SIZE && !fclose(out));
    printf("RGBA %d/%d\n",W*H,W*H);
}
