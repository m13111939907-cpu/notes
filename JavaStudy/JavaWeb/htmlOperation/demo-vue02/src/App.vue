<script setup>
import {ref} from 'vue'
  let count =ref(1);
  function add(){
    count.value++;
  }
  function sub(){
    count.value--;
  }
  
</script>

<template>
  <button @click="add">+</button>
  <button v-text="count"></button>
  <button @click="sub">-</button>
</template>   