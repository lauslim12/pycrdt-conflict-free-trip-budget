<script setup lang="ts">
import QrcodeVue from "qrcode.vue";

defineProps<{ value: string; label: string }>();
</script>

<template>
	<QrcodeVue :value="value" :size="180" render-as="svg" :aria-label="label" />
</template>
