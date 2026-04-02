<script setup>
import HelloWorld from './components/HelloWorld.vue'
</script>

<template>
  <div class="app">
    <nav class="nav-menu">
      <router-link to="/">首页</router-link> |
      <router-link to="/upload">数据上传</router-link> |
      <router-link to="/visualization">数据可视化</router-link> |
      <router-link to="/analysis">学情分析</router-link> |
      <router-link to="/report">报告生成</router-link>
    </nav>
    <router-view></router-view>
  </div>
</template>

<style scoped>
.app {
  padding: 20px;
}

.nav-menu {
  margin-bottom: 20px;
  padding: 10px;
  background-color: #f5f5f5;
}

.nav-menu a {
  margin: 0 10px;
  text-decoration: none;
  color: #333;
}

.nav-menu a.router-link-active {
  color: #42b983;
  font-weight: bold;
}
</style>
